<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · extra page Standalone TUI and Model Control · fetched 2026-11-13 -->

# Standalone TUI and Model Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e-host-matrix.yml](.github/workflows/e2e-host-matrix.yml)
- [docs/USERGUIDE.md](docs/USERGUIDE.md)
- [docs/e2e-host-matrix.md](docs/e2e-host-matrix.md)
- [plugins/ruflo-console/.gitignore](plugins/ruflo-console/.gitignore)
- [plugins/ruflo-console/hooks/help-topics-more.ts](plugins/ruflo-console/hooks/help-topics-more.ts)
- [plugins/ruflo-console/hooks/model-tools.ts](plugins/ruflo-console/hooks/model-tools.ts)
- [plugins/ruflo-console/hooks/settings.ts](plugins/ruflo-console/hooks/settings.ts)
- [plugins/ruflo-console/hooks/views/control.ts](plugins/ruflo-console/hooks/views/control.ts)
- [plugins/ruflo-console/hooks/views/settings.ts](plugins/ruflo-console/hooks/views/settings.ts)
- [plugins/ruflo-console/scripts/build-tui.mjs](plugins/ruflo-console/scripts/build-tui.mjs)
- [plugins/ruflo-console/scripts/e2e-control.sh](plugins/ruflo-console/scripts/e2e-control.sh)
- [plugins/ruflo-console/tests/control-guards.spec.ts](plugins/ruflo-console/tests/control-guards.spec.ts)
- [plugins/ruflo-console/tests/fixtures/control-setup.ts](plugins/ruflo-console/tests/fixtures/control-setup.ts)
- [plugins/ruflo-console/tests/help-docs.spec.ts](plugins/ruflo-console/tests/help-docs.spec.ts)
- [plugins/ruflo-console/tests/model-tools.spec.ts](plugins/ruflo-console/tests/model-tools.spec.ts)
- [plugins/ruflo-console/tests/pending-expiry.spec.ts](plugins/ruflo-console/tests/pending-expiry.spec.ts)
- [plugins/ruflo-console/tests/tui-actions.spec.ts](plugins/ruflo-console/tests/tui-actions.spec.ts)
- [plugins/ruflo-console/tests/tui-boundary.spec.ts](plugins/ruflo-console/tests/tui-boundary.spec.ts)
- [plugins/ruflo-console/tests/tui-host.spec.ts](plugins/ruflo-console/tests/tui-host.spec.ts)
- [plugins/ruflo-console/tests/tui-nav.spec.ts](plugins/ruflo-console/tests/tui-nav.spec.ts)
- [plugins/ruflo-console/tests/tui-parity.spec.ts](plugins/ruflo-console/tests/tui-parity.spec.ts)
- [plugins/ruflo-console/tests/tui-render.spec.ts](plugins/ruflo-console/tests/tui-render.spec.ts)
- [plugins/ruflo-console/tests/tui-session.spec.ts](plugins/ruflo-console/tests/tui-session.spec.ts)
- [plugins/ruflo-console/tsconfig.json](plugins/ruflo-console/tsconfig.json)
- [plugins/ruflo-console/tui/ansi.ts](plugins/ruflo-console/tui/ansi.ts)
- [plugins/ruflo-console/tui/main.ts](plugins/ruflo-console/tui/main.ts)
- [plugins/ruflo-console/tui/node-host.ts](plugins/ruflo-console/tui/node-host.ts)
- [plugins/ruflo-console/tui/parity.ts](plugins/ruflo-console/tui/parity.ts)
- [plugins/ruflo-console/tui/pinned.ts](plugins/ruflo-console/tui/pinned.ts)
- [plugins/ruflo-console/tui/run.ts](plugins/ruflo-console/tui/run.ts)
- [plugins/ruflo-console/tui/session.ts](plugins/ruflo-console/tui/session.ts)
- [plugins/ruflo-mods/hooks/describe/hints.ts](plugins/ruflo-mods/hooks/describe/hints.ts)
- [plugins/ruflo-mods/hooks/describe/index.ts](plugins/ruflo-mods/hooks/describe/index.ts)
- [plugins/ruflo-mods/tests/describe.test.ts](plugins/ruflo-mods/tests/describe.test.ts)
- [scripts/e2e/host-matrix.mjs](scripts/e2e/host-matrix.mjs)
- [scripts/e2e/leg-claude.mjs](scripts/e2e/leg-claude.mjs)
- [scripts/e2e/leg-codex.mjs](scripts/e2e/leg-codex.mjs)
- [scripts/e2e/leg-openrouter.mjs](scripts/e2e/leg-openrouter.mjs)
- [scripts/e2e/lib.mjs](scripts/e2e/lib.mjs)
- [scripts/live-ruflo-mods-compact.mjs](scripts/live-ruflo-mods-compact.mjs)
- [v3/@claude-flow/cli/__tests__/mcp-bin-resources-capability.test.ts](v3/@claude-flow/cli/__tests__/mcp-bin-resources-capability.test.ts)
- [v3/@claude-flow/cli/__tests__/mcp-resources-capability-honesty.test.ts](v3/@claude-flow/cli/__tests__/mcp-resources-capability-honesty.test.ts)
- [v3/@claude-flow/cli/__tests__/tui-command.test.ts](v3/@claude-flow/cli/__tests__/tui-command.test.ts)
- [v3/@claude-flow/cli/src/commands/tui.ts](v3/@claude-flow/cli/src/commands/tui.ts)
- [v3/docs/adr/ADR-444-claude-controls-the-console.md](v3/docs/adr/ADR-444-claude-controls-the-console.md)
- [v3/docs/adr/ADR-450-mod-system-threat-model.md](v3/docs/adr/ADR-450-mod-system-threat-model.md)
- [v3/docs/adr/ADR-451-mod-capability-roadmap.md](v3/docs/adr/ADR-451-mod-capability-roadmap.md)
- [v3/docs/adr/ADR-488-compact-keep-upgrade.md](v3/docs/adr/ADR-488-compact-keep-upgrade.md)
- [v3/docs/adr/ADR-489-ruflo-tui-standalone-console.md](v3/docs/adr/ADR-489-ruflo-tui-standalone-console.md)
- [v3/docs/adr/ADR-490-three-host-e2e-integration-loop.md](v3/docs/adr/ADR-490-three-host-e2e-integration-loop.md)
- [v3/docs/validation/mod-api-coverage-2026-10.md](v3/docs/validation/mod-api-coverage-2026-10.md)
- [v3/docs/validation/ruflo-mods-compact-live-2026-10.md](v3/docs/validation/ruflo-mods-compact-live-2026-10.md)

</details>



This page documents the standalone Terminal User Interface (TUI) for Ruflo, implemented by the `ruflo tui` CLI command [v3/@claude-flow/cli/src/commands/tui.ts:1-16](), the console's runtime components under `plugins/ruflo-console/tui/`, the build system for producing the TUI bundle, and the model-control access levels that govern the console tools exposed to the AI model [plugins/ruflo-console/hooks/model-tools.ts:1-7](). This standalone TUI reuses the console views from the Claude Code mod but runs as an independent terminal application. Furthermore, the page explains the model-control permission levels (`off`, `read`, `write`, `manage`, `full`) that constrain model-driven automation commands with a threat model context [v3/docs/adr/ADR-450-mod-system-threat-model.md:1-51]().

---

## 1. Purpose and Scope

Ruflo ships a powerful in-terminal console UI for monitoring and controlling multi-agent AI orchestration sessions. Originally implemented within the Claude Code IDE as a plugin ("the console cockpit"), the TUI also runs standalone via the `ruflo tui` command. This standalone mode enables users to run the console completely inside their system terminal, without requiring Claude Code, while retaining the same core views and user workflows.

This documentation covers:

- The `ruflo tui` CLI command that bootstraps the terminal UI.
- The `plugins/ruflo-console/tui/` runtime components that compose the UI and host interface:
  - Session state and controller (`session.ts`).
  - Terminal rendering and ANSI control (`ansi.ts`).
  - Paging, navigation, pinned sections, and parity logic (`parity.ts`, `pinned.ts`).
  - Node host integration to provide CLI and API access for Codex and OpenRouter (`node-host.ts`).
- The `scripts/build-tui.mjs` script that bundles the TUI runtime for consumption by the CLI command.
- The model-control levels and the exposed console tools (`console_state`, `console_open`, `console_set`, `console_run`) [plugins/ruflo-console/hooks/model-tools.ts:45-50](), with their associated threat model considerations [v3/docs/adr/ADR-450-mod-system-threat-model.md:1-51]().

Sources: `v3/@claude-flow/cli/src/commands/tui.ts:1-16](), [plugins/ruflo-console/hooks/model-tools.ts:1-7](), [v3/docs/adr/ADR-450-mod-system-threat-model.md:1-51]()`

---

## 2. The `ruflo tui` CLI Command

The command implementation is in `v3/@claude-flow/cli/src/commands/tui.ts`. It orchestrates locating the TUI bundle and launching it, applying command-line flags and environment variables relevant to rendering and AI page configuration.

### Key Characteristics:

- Loads the TUI bundle `plugins/ruflo-console/dist/tui.mjs` **only from the CLI's own install location** via `ownPluginDirs()` [v3/@claude-flow/cli/src/commands/tui.ts:32-38](), never from the user's working directory or node_modules higher in the path, for security and reproducibility.
- Supports these modes:
  - **Interactive terminal mode**: Runs TUI with full interactivity [v3/@claude-flow/cli/src/commands/tui.ts:11-12]().
  - **Plain mode (`--plain`)**: Outputs a single static frame of the selected view as plain text for scripts, CI, or non-interactive terminals [v3/@claude-flow/cli/src/commands/tui.ts:14]() [v3/@claude-flow/cli/__tests__/tui-command.test.ts:116-129]().
- Built-in CLI options include:
  - `--view <page>`: The starting page (`overview`, `cost`, `swarm`, `events`, `missions`, `ai`) [v3/@claude-flow/cli/src/commands/tui.ts:27-79]().
  - `--ai / --no-ai`: Enable or disable the AI page [v3/@claude-flow/cli/src/commands/tui.ts:80]().
  - `--model`: Model name for AI page's OpenRouter [v3/@claude-flow/cli/src/commands/tui.ts:81]().
  - `--max-spend-usd`: Cost cap for the AI session [v3/@claude-flow/cli/src/commands/tui.ts:82]().
  - `--convo-targets`: Additional OpenAI-compatible endpoints for API calls [v3/@claude-flow/cli/src/commands/tui.ts:83]().
  - Console look and animation flags: `--look bbs|orbital|plain`, `--fps <0-30>`, `--no-anim`, `--no-pictures`, `--boot` [v3/@claude-flow/cli/src/commands/tui.ts:84-89]().
  - `--mouse`: Enable mouse event reporting [v3/@claude-flow/cli/src/commands/tui.ts:88]().
- The AI page (key 6) uses Codex pinned to 0.162.0 or OpenRouter endpoints, but is read-only for Codex, and asks for user confirmation before sending each question [v3/@claude-flow/cli/src/commands/tui.ts:1-16]().
- If the bundle is missing, prints a message and exits with error code 1, stably degrading [v3/@claude-flow/cli/src/commands/tui.ts:9-10]().
- Refuses unknown view names with exit code 2 [v3/@claude-flow/cli/src/commands/tui.ts:9-10]() [v3/@claude-flow/cli/__tests__/tui-command.test.ts:53-57]().

### Core Functions:

- `locateTuiBundle(startDir: string = __dirname): string | null`: Searches own install locations for the TUI bundle path [v3/@claude-flow/cli/src/commands/tui.ts:32-38]().
- `lookFlags(flags)`: Parses and validates look & animation flags [v3/@claude-flow/cli/src/commands/tui.ts:47-63]().
- `aiPage(flags)`: Extracts AI page-specific options from CLI flags and environment variables [v3/@claude-flow/cli/src/commands/tui.ts:66-73]().

### Example CLI invocation:

```bash
npx ruflo tui --view swarm --model openai/gpt-4o-mini --max-spend-usd 0.1
```

Sources: `v3/@claude-flow/cli/src/commands/tui.ts:1-91](), [v3/@claude-flow/cli/__tests__/tui-command.test.ts:53-129]()`

---

## 3. Console TUI Runtime Components

Contained in `plugins/ruflo-console/tui/`, the runtime implements the core UI experience by rendering console views, handling input/output, and managing state [plugins/ruflo-console/tui/run.ts:1-5]() [plugins/ruflo-console/tui/session.ts]().

### 3.1 Session Management (`session.ts`)

This module manages a single standalone TUI session, encapsulating:

- The console state (derived from the shared console `hooks/state`).
- The UI controller that processes inputs and orchestrates view rendering.
- The "host" abstraction that adapts Node.js environment functions for the UI runtime.
- The AI page handler for Codex or OpenRouter interaction.
- Page navigation and pinned UI elements.
- Methods for rendering frames, redrawing on terminal resize, and managing user prompts.

Key exports:

- `openSession(options: SessionOptions, host?: Host): Session`: Instantiates a standalone TUI session with the provided options and a Node host.
- `TUI_VIEWS`: The list of main console pages (`overview`, `cost`, `swarm`, `events`, `missions`, `ai`).
- Page type definitions and session state interfaces.

Sources: `plugins/ruflo-console/tui/session.ts:1-134]()`

### 3.2 Terminal I/O and Rendering (`run.ts`, `ansi.ts`, `pinned.ts`)

- `run.ts`: Owns the terminal screen buffer (`TuiInput`, `TuiOutput`, `TuiIO`), keyboard input handling, and main event loop. Supports raw terminal mode, alternate screen buffer, and a footer with key hints and navigation bars [plugins/ruflo-console/tui/run.ts:1-30]().
- `ansi.ts`: Provides ANSI escape sequence utilities, color depth detection (`depthOf`), width calculations (`widthOf`), sanitizing output (`clean`), and rendering logic for console elements like boxes, texts, buttons, and pictures [plugins/ruflo-console/tui/ansi.ts]().
- `pinned.ts`: Manages pinned lines displayed under the page bar, typically the confirmation card or last action result.

The terminal runtime observes terminal resize events, redraws views accordingly, and supports mouse input reports optionally [plugins/ruflo-console/tui/run.ts:29-58]().

Sources: `plugins/ruflo-console/tui/run.ts:1-110](), [plugins/ruflo-console/tui/ansi.ts]()`

### 3.3 Page Navigation and Parity (`parity.ts`)

This module maintains parity between the standalone TUI's page IDs (`PAGE_IDS`) and the known console views (`TUI_VIEWS`) [plugins/ruflo-console/tui/parity.ts]() [plugins/ruflo-console/tui/run.ts:8-9]().

- Supports page switching via numeric keys `1-6` or letters (`o`, `c`, `s`, `e`, `m`, `a`) mapping to Overview, Cost, Swarm, Events, Missions, and AI [plugins/ruflo-console/tui/run.ts:51-53]() [plugins/ruflo-console/tests/tui-nav.spec.ts:66-74]().
- Provides page bar rendering (`navLine`) and key hints (`keyLine`) depending on terminal width [plugins/ruflo-console/tui/run.ts:55-101]().

Sources: `plugins/ruflo-console/tui/parity.ts](), [plugins/ruflo-console/tui/run.ts:51-101](), [plugins/ruflo-console/tests/tui-nav.spec.ts:66-107]()`

### 3.4 Node Host Integration (`node-host.ts`)

The standalone console runs the AI pages by integrating:

- Codex CLI (pinned version 0.162.0) launched as a child process for interaction with the AI model.
- OpenRouter endpoints via HTTP fetch.
- The `node-host.ts` creates a `Host` that supports file system access, command execution, HTTP calls, and stubbed functions for UI interactions (which are no-ops in standalone mode).

Sources: `plugins/ruflo-console/tui/node-host.ts](), [v3/docs/adr/ADR-489-ruflo-tui-standalone-console.md:21-75]()`

---

## 4. Building the TUI Bundle: `build-tui.mjs`

Located at `plugins/ruflo-console/scripts/build-tui.mjs`, this ESBuild script bundles the entire TUI runtime and its dependencies into a single minified ES module (`tui.mjs`) inside `plugins/ruflo-console/dist/` [v3/docs/adr/ADR-489-ruflo-tui-standalone-console.md:71-75]().

- Bundles `tui/main.ts` and all reached dependencies, including `session.ts`, `run.ts`, `ansi.ts`, and the views.
- Tree-shakes unused code while respecting the "same code path" principle: the same console views used in Claude Code mod and standalone are bundled [v3/docs/adr/ADR-489-ruflo-tui-standalone-console.md:13-16]().
- Resulting bundle size on mainline: ~1.2 MiB minified, ~437 KiB gzipped [v3/docs/adr/ADR-489-ruflo-tui-standalone-console.md:71-75]().

Sources: `plugins/ruflo-console/scripts/build-tui.mjs](), [v3/docs/adr/ADR-489-ruflo-tui-standalone-console.md:71-75]()`

---

## 5. Model Control Access Levels and Console Tools

Model control defines what operations the AI model may perform through console automation tools [plugins/ruflo-console/hooks/model-tools.ts:1-7](). This limits accidental or malicious disruptive actions by AI-driven automation.

### 5.1 Access Levels

The model-control levels (`ControlLevel`) are defined as [plugins/ruflo-console/hooks/model-tools.ts:27-28]():

| Level   | Description                                  |
|---------|----------------------------------------------|
| `off`   | No access; the model cannot control the console. |
| `read`  | Read-only actions allowed; no writes or commands. |
| `write` | Can write to local state and files but no network or critical actions. |
| `manage`| Management-level actions (network, agent control) allowed. |
| `full`  | Full unrestricted control of console tools. |

Levels are enforced in the tooling layer and controlled by `settings.ai.modelControl` and environment variables (`RUFLO_CONSOLE_CONTROL`) [plugins/ruflo-console/hooks/model-tools.ts:40-42]() [plugins/ruflo-console/tests/model-tools.spec.ts:21-95]().

### 5.2 Console Tools: `console_state`, `console_open`, `console_set`, `console_run`

The console exposes four main model tools under `TOOL_PREFIX` (`mcp__ruflo-console__`) guarded by access levels [plugins/ruflo-console/hooks/model-tools.ts:26-50]():

- `console_state`: Read the ruflo console state, open page, screen text, palette entries, and pending confirmations (`needs: 'read'`) [plugins/ruflo-console/hooks/model-tools.ts:46]().
- `console_open`: Open a page or view of the ruflo console (`needs: 'read'`) [plugins/ruflo-console/hooks/model-tools.ts:47]().
- `console_set`: Fill a field on a console page (`needs: 'write'`) [plugins/ruflo-console/hooks/model-tools.ts:48]().
- `console_run`: Run a palette entry by its ID with optional text (`needs: 'read'` for read-only entries; higher classes enforced dynamically) [plugins/ruflo-console/hooks/model-tools.ts:49]().

Actions are classified (`ActionClass`) into `read`, `write`, `network`, `install`, `spend`, or `delete` based on keyword matching (`DELETE`, `SPEND`, `INSTALL`, `NETWORK`) and declared attributes [plugins/ruflo-console/hooks/model-tools.ts:31-72](). Confirmation behavior is governed by `modelConfirm` (`ask` vs `auto`) [plugins/ruflo-console/hooks/model-tools.ts:29]().

Sources: `plugins/ruflo-console/hooks/model-tools.ts:1-477](), [plugins/ruflo-console/tests/model-tools.spec.ts:1-99]()`

---

## 6. Component Interaction and Data Flow

The diagram below illustrates the interaction between the `ruflo tui` CLI command, the TUI bundle runtime, session management, and the model control tools, bridging natural language workflows to underlying code entities:

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        U["User Terminal Input"]
        AI_Q["AI Prompt / Question"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CLI["tuiCommand\n(v3/@claude-flow/cli/src/commands/tui.ts)"]
        BUNDLE["TUI Bundle\n(plugins/ruflo-console/dist/tui.mjs)"]
        SESSION["openSession()\n(plugins/ruflo-console/tui/session.ts)"]
        HOST["Node Host\n(plugins/ruflo-console/tui/node-host.ts)"]
        RENDER["Terminal Renderer\n(plugins/ruflo-console/tui/run.ts)"]
        AI_PAGE["AI Page Handler\n(session.ts / AI Subsystem)"]
        TOOLS["Model Tools Server\n(plugins/ruflo-console/hooks/model-tools.ts)"]
        ACL["Model Control Gate\n(allows() & classOf())"]
    end

    U --> CLI
    CLI --> BUNDLE
    BUNDLE --> SESSION
    SESSION --> HOST
    SESSION --> RENDER
    RENDER --> U
    AI_Q --> AI_PAGE
    AI_PAGE --> HOST
    AI_PAGE --> TOOLS
    TOOLS --> ACL
    ACL --> HOST
```

Sources: `v3/@claude-flow/cli/src/commands/tui.ts:1-91](), [plugins/ruflo-console/tui/session.ts:1-134](), [plugins/ruflo-console/hooks/model-tools.ts:1-50]()`

---

## 7. Mapping Console Views to Code Entities

This diagram maps the named TUI pages accessible in the standalone console and Claude Code plugin to their corresponding code modules and responsibilities:

```mermaid
flowchart TD
    subgraph Views ["Natural Language Pages"]
        OVERVIEW["Overview View"]
        COST["Cost View"]
        SWARM["Swarm View"]
        EVENTS["Events View"]
        MISSIONS["Missions View"]
        AI_VIEW["AI View"]
    end

    subgraph CodeEntities ["Code Entity Registry"]
        VIEWS_DIR["Console Views Catalog\n(plugins/ruflo-console/hooks/views/)"]
        PANE["Pane Views\n(plugins/ruflo-console/hooks/views/pane.ts)"]
        SESSION["Session Runtime\n(plugins/ruflo-console/tui/session.ts)"]
        ANSI["ANSI Renderer\n(plugins/ruflo-console/tui/ansi.ts)"]
    end

    OVERVIEW --> VIEWS_DIR
    COST --> VIEWS_DIR
    SWARM --> VIEWS_DIR
    EVENTS --> VIEWS_DIR
    MISSIONS --> VIEWS_DIR
    AI_VIEW --> SESSION

    VIEWS_DIR --> PANE
    PANE --> SESSION
    SESSION --> ANSI
```

Sources: `plugins/ruflo-console/tui/session.ts:1-134](), [plugins/ruflo-console/hooks/views/pane.ts]()`

---

## 8. Threat Model Summary for Model Control

As documented in ADR-450, model-driven console tools present several trust boundaries and attack vectors [v3/docs/adr/ADR-450-mod-system-threat-model.md:1-51]():

- **Model to Console:** The model can issue commands via `console_*` tools (`console_state`, `console_open`, `console_set`, `console_run`) [plugins/ruflo-console/hooks/model-tools.ts:45-50]() but only within its ACL level (`off`, `read`, `write`, `manage`, `full`) [plugins/ruflo-console/hooks/model-tools.ts:27-28]().
- **Action Under-Classification (T1):** Addressed by robust stemmed word matching (`DELETE`, `SPEND`, `INSTALL`, `NETWORK`) ensuring destructive commands (e.g. `dt-term-exec`, `stop the swarm`) cannot be trivially disguised or bypassed under `write` permissions [v3/docs/adr/ADR-450-mod-system-threat-model.md:53-60]().
- **Sanitization & Guards:** All data entering prompts, state files, or drawn screens is passed through sanitizers (`plain()`, secret detectors) to prevent prompt injection and credential leaks.

Sources: `v3/docs/adr/ADR-450-mod-system-threat-model.md:1-60](), [plugins/ruflo-console/hooks/model-tools.ts:45-72]()`

---

# Summary Table

| Topic                           | Code Locations & References                                         |
|--------------------------------|--------------------------------------------------------------------|
| `ruflo tui` command            | `v3/@claude-flow/cli/src/commands/tui.ts:1-91`                     |
| Console TUI session management | `plugins/ruflo-console/tui/session.ts:1-134`                       |
| Terminal I/O and rendering     | `plugins/ruflo-console/tui/run.ts:1-110`                           |
| Node host integration          | `plugins/ruflo-console/tui/node-host.ts`                           |
| TUI bundle build               | `plugins/ruflo-console/scripts/build-tui.mjs`                      |
| Model control access levels    | `plugins/ruflo-console/hooks/model-tools.ts:1-50`                  |
| Threat model for model control | `v3/docs/adr/ADR-450-mod-system-threat-model.md:1-60`              |

---

# References for Further Exploration

- ADR-489: Standalone TUI design decisions and implementation phases (`v3/docs/adr/ADR-489-ruflo-tui-standalone-console.md`).
- ADR-450: Model-control threat model and capabilities (`v3/docs/adr/ADR-450-mod-system-threat-model.md`).
- Tests verifying the TUI boundary and console tools (`plugins/ruflo-console/tests/tui-nav.spec.ts`, `plugins/ruflo-console/tests/model-tools.spec.ts`).

---

