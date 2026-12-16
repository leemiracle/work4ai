# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [README_ar.md](README_ar.md)
- [README_de.md](README_de.md)
- [README_es.md](README_es.md)
- [README_fa.md](README_fa.md)
- [README_fr.md](README_fr.md)
- [README_id.md](README_id.md)
- [README_it.md](README_it.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_pl.md](README_pl.md)
- [app/package.json](app/package.json)
- [app/script/fast](app/script/fast)
- [app/src/engine/apk.ts](app/src/engine/apk.ts)
- [app/src/engine/apple.ts](app/src/engine/apple.ts)
- [app/src/workbench/Dock.tsx](app/src/workbench/Dock.tsx)
- [app/src/workbench/ResourceView.tsx](app/src/workbench/ResourceView.tsx)
- [app/tests/apple-bundles.test.ts](app/tests/apple-bundles.test.ts)

</details>



Eleven is an agent-first reverse-engineering desktop application (a READE) designed for macOS, Windows, and Linux [README.md:12]. It pairs native GUI performance—rendered via React on GPUI (`@gpuix/react`) [README.md:26]—with the Agent Client Protocol (ACP) and Model Context Protocol (MCP) [README.md:24, AGENTS.md:20]. This architecture enables autonomous and semi-autonomous coding agents to inspect binaries, modify types, trace control-flow graphs, and suggest byte patches while the user oversees actions in real time [README.md:24].

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & Subsystems"]
        AppShell["Application Shell & Routing"]
        EngineSub["Analysis Backends (Ghidra, Rizin, jadx)"]
        AgentSub["Agent Registry & MCP Bridge"]
        WorkbenchSub["Analysis Workbench & Code Views"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        AppTSX["app/src/App.tsx & app/src/Shell.tsx"]
        EngineREA["app/src/engine/rea.ts & procedures.ts"]
        BridgeMCP["app/src/bridge/mcp.ts & app/src/agents/"]
        WorkbenchDir["app/src/workbench/"]
    end

    AppShell --> AppTSX
    EngineSub --> EngineREA
    AgentSub --> BridgeMCP
    WorkbenchSub --> WorkbenchDir

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
*Sources: [README.md:24-26](), [AGENTS.md:8-21]()*

---

## Major Subsystems & Child Pages

Eleven's codebase is structured into modular subsystems covering target ingestion, backend analysis management, workbench rendering, agent orchestration, and platform packaging. Because this is a parent overview page, detailed architectural breakdowns are delegated to the following child pages:

- **1.1 Getting Started & Development Workflow** — Covers installation prerequisites, environment variables (`GHIDRA_INSTALL_DIR`, `ELEVEN_*`), Bun build scripts (`dev`, `start`, `fast`, `typecheck`), repository layout, and contributor conventions [README.md:51-112, app/package.json:5-11].
- **1.2 Application Startup & Shell** — Details the bootstrap sequence in `src/main.tsx`, screen routing in `App.tsx`, the frosted window wrapper in `Shell.tsx`, theme context configuration, error boundaries, and telemetry [AGENTS.md:9-11].
- **1.3 Onboarding / Welcome Flow** — Explains the setup wizard execution steps, engine detection procedures, agent configuration, keymap selection, and decompiler checks [README.md:69-74, AGENTS.md:15].

```mermaid
graph TD
    subgraph StartupFlow["Application Bootstrap & Setup"]
        MainEntry["Bootstrap Entry Point"] --> AppRouter["Screen Router"]
        AppRouter --> ShellWrapper["Shell & Theme Wrapper"]
        ShellWrapper --> WelcomeWizard["Onboarding & Engine Detector"]
    end

    subgraph SymbolMapping["Code Identifiers & Files"]
        S1["app/src/main.tsx"]
        S2["app/src/App.tsx"]
        S3["app/src/Shell.tsx"]
        S4["app/src/welcome/"]
    end

    MainEntry -.-> S1
    AppRouter -.-> S2
    ShellWrapper -.-> S3
    WelcomeWizard -.-> S4

    style StartupFlow fill:none,stroke:#000,stroke-width:1px
    style SymbolMapping fill:none,stroke:#000,stroke-width:1px
```
*Sources: [AGENTS.md:9-15](), [app/package.json:6-7]()*

---

## Big Picture Architecture

At runtime, Eleven bridges binary analysis infrastructure (such as Ghidra via REA or Rizin) with modern LLM agents through a dedicated MCP tool server (`src/bridge/`) [README.md:26, AGENTS.md:20]. User interface components leverage GPUIX primitives for high-performance GPU-accelerated rendering, while project states and transactions are managed through reactive stores and transaction logs (`src/engine/edits.ts`) [README.md:26].

Sources: [README.md:24-40](), [AGENTS.md:8-22]()

---

# Page: Getting Started & Development Workflow

# Getting Started & Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README_ar.md](README_ar.md)
- [README_de.md](README_de.md)
- [README_es.md](README_es.md)
- [README_fa.md](README_fa.md)
- [README_fr.md](README_fr.md)
- [README_id.md](README_id.md)
- [README_it.md](README_it.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_pl.md](README_pl.md)
- [app/package.json](app/package.json)
- [app/script/fast](app/script/fast)
- [app/scripts/showcase-shots.tsx](app/scripts/showcase-shots.tsx)

</details>



This page provides full technical documentation for setting up the development environment, configuring environment variables, running build and test scripts via Bun, understanding the repository layout, and adhering to contributing conventions for Eleven.

---

## 1. Repository Layout & Architecture

Eleven is structured around an `app/` directory containing the React frontend powered by GPUIX (`@gpuix/react` and `@gpuix/native`), backed by external binary analysis tools (`Ghidra`, `Rizin`, `jadx`) and agent integrations through the Agent Client Protocol (ACP) and Model Context Protocol (MCP).

```mermaid
graph TD
    Root["/ (Repo Root)"] --> App["app/ (Frontend & Bundle)"]
    Root --> Launch["launch/ (Remotion Launch Videos)"]
    App --> Src["src/ (TypeScript Source)"]
    App --> Script["script/ (Build & Packaging)"]
    App --> Assets["assets/ (UI Assets & Icons)"]
    App --> Skills["skills/ (Playbooks & SKILL.md)"]
    App --> Locales["locales/ (i18n Dictionaries)"]
    
    sub:Sources["Source Layout"]
    Src --> Main["main.tsx"]
    Src --> AppTsx["App.tsx"]
    Src --> Core["Core Subsystems"]

    classDef default stroke:#333,fill:#fff;
```

**Sources:**
- `README.md:77-113` [README.md:77-113]()
- `app/package.json:1-31` [app/package.json:1-31]()

---

## 2. Environment Variables & Toolchain Configuration

Eleven operates across macOS, Windows, and Linux, discovering external analysis backends and debugging tools via optional environment variables or standard installation search paths.

| Variable | Description | Default / Discovery Path |
| --- | --- | --- |
| `GHIDRA_INSTALL_DIR` | Path to Ghidra 12.x installation | `~/.local/share`, `~/Applications`, or auto-discovered |
| `JAVA_HOME` | JDK (version 21+) runtime for Ghidra | System default / `brew install openjdk@21` |
| `ELEVEN_REA` | Path to REA 6.x checkout | Sibling checkout (`../rea`) |
| `ELEVEN_RIZIN` | Path to Rizin binary | Auto-discovered or bundled |
| `ELEVEN_JADX` | Path to jadx for Android APK analysis | Auto-discovered |
| `ELEVEN_APKTOOL` | Path to apktool for smali extraction | Optional; auto-discovered |
| `ELEVEN_LLDB_DAP` | Path to `lldb-dap` executable | Used for live debugging (`useDebug`) |
| `ELEVEN_SUPPORT` | Root directory for projects & settings | `~/Library/Application Support/Eleven` (OS-dependent) |
| `ELEVEN_CACHE` | Decompiled code and dossier cache | OS cache directories |
| `ELEVEN_PROJECTS_DIR` | Default save path for `.eleven` files | `~/Documents/Eleven` |

```mermaid
graph TD
    EnvInit["Environment Initialization"] --> CheckVars{{"Check ELEVEN_* vars"}}
    CheckVars -->|Set| CustomPath["Use Custom Binary Path"]
    CheckVars -->|Unset| AutoDiscover["Scan ~/.local/share & Applications"]
    AutoDiscover --> Fallback["Fallback to Bundled/Default Tools"]

    classDef default stroke:#333,fill:#fff;
```

**Sources:**
- `README.md:98-113` [README.md:98-113]()

---

## 3. Bun Scripts & Development Workflow

The project uses [Bun](https://bun.sh) as its package manager and runtime. All application scripts are defined in `app/package.json`.

```json
"scripts": {
  "dev": "bun --hot src/main.tsx",
  "start": "bun src/main.tsx",
  "fast": "script/fast",
  "typecheck": "tsc --noEmit",
  "bundle": "script/bundle-macos"
}
```

- **`bun run dev [file]`**: Launches the application with hot module reloading (`--hot`), optionally loading a target binary or project file passed as an argument. Entry point is `src/main.tsx` [app/package.json:6]().
- **`bun start`**: Executes the application normally without hot reload [app/package.json:7]().
- **`bun run fast`**: Invokes `script/fast` to compile, minify, and run bytecode generation with production React bindings [app/script/fast:1-24]().
- **`bun run typecheck`**: Runs TypeScript type checking via `tsc --noEmit` [app/package.json:9]().

```mermaid
graph TD
    DevStart["bun run dev [file]"] --> HotReload["bun --hot src/main.tsx"]
    HotReload --> MainTsx["src/main.tsx (Bootstrap)"]
    
    FastScript["bun run fast"] --> Compile["bun build --compile --minify --bytecode"]
    Compile --> Symlinks["Link assets, skills, locales, rea, rizin"]
    Symlinks --> ExecFast["Execute build/fast/bin/eleven"]

    classDef default stroke:#333,fill:#fff;
```

**Sources:**
- `app/package.json:1-11` [app/package.json:1-11]()
- `app/script/fast:1-25` [app/script/fast:1-24]()

---

## 4. Fast Execution Pipeline (`script/fast`)

The `script/fast` script simulates a production release build by packaging the TypeScript codebase into a standalone binary using Bun's native compilation flags (`--compile --minify --bytecode`), while symlinking local development resources to avoid unnecessary copying [app/script/fast:1-24]().

```mermaid
graph TD
    FastInvoke["script/fast execution"] --> MkDirs["Create build/fast dirs"]
    MkDirs --> BunCompile["bun build --compile --minify --bytecode --define process.env.NODE_ENV='production'"]
    BunCompile --> SymlinkResources["Symlink assets, skills, locales, vendor"]
    SymlinkResources --> SymlinkNative["Link @gpuix/native .node module"]
    SymlinkNative --> SymlinkRea["Link REA backend source"]
    SymlinkRea --> RunBinary["Exec build/fast/bin/eleven"]

    classDef default stroke:#333,fill:#fff;
```

**Sources:**
- `app/script/fast:1-25` [app/script/fast:1-24]()

---

## 5. Contributing Conventions & Code Standards

When contributing to Eleven, observe the following architectural and coding standards:
1. **Type Safety:** Maintain strict TypeScript compliance. Run `bun run typecheck` before submitting patches. Avoid `any` types.
2. **GPUIX Rendering:** All UI components are rendered natively on GPUI via `@gpuix/react`. Do not import DOM-specific browser APIs.
3. **State Management:** Follow unidirectional data flow using reducers and context providers (e.g., theme context, thread reducer).
4. **Agent Protocol Adherence:** All AI interactions must conform to the [Agent Client Protocol (ACP)](https://agentclientprotocol.com) and expose tools via Model Context Protocol (MCP) handlers.
5. **Commit & PR Conventions:** Reference affected components clearly, ensure all test suites pass, and maintain platform independence across macOS, Windows, and Linux targets.

**Sources:**
- `README.md:24-45` [README.md:24-45]()
- `app/package.json:1-31` [app/package.json:1-31]()

---

# Page: Application Startup & Shell

# Application Startup & Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/script/bundle-linux](app/script/bundle-linux)
- [app/script/bundle-macos](app/script/bundle-macos)
- [app/script/bundle-windows](app/script/bundle-windows)
- [app/src/App.tsx](app/src/App.tsx)
- [app/src/Shell.tsx](app/src/Shell.tsx)
- [app/src/components/ErrorBoundary.tsx](app/src/components/ErrorBoundary.tsx)
- [app/src/components/kit.tsx](app/src/components/kit.tsx)
- [app/src/i18n/index.ts](app/src/i18n/index.ts)
- [app/src/keys/useMenuBar.ts](app/src/keys/useMenuBar.ts)
- [app/src/lib/telemetry.ts](app/src/lib/telemetry.ts)
- [app/src/settings/model.ts](app/src/settings/model.ts)
- [app/src/theme.tsx](app/src/theme.tsx)
- [app/src/window.tsx](app/src/window.tsx)
- [app/src/workbench/DiffView.tsx](app/src/workbench/DiffView.tsx)
- [app/src/workbench/diff.ts](app/src/workbench/diff.ts)
- [app/tests/crash-page.test.tsx](app/tests/crash-page.test.tsx)
- [app/tests/m8-diff.test.ts](app/tests/m8-diff.test.ts)
- [app/tests/settings-appearance.test.tsx](app/tests/settings-appearance.test.tsx)
- [app/tests/telemetry.test.ts](app/tests/telemetry.test.ts)

</details>



This page covers the core application bootstrap sequence in `window.tsx`, the screen routing and state container logic in `App.tsx`, the structural layout provided by `Shell.tsx`, the styling system in `theme.tsx`, as well as error boundaries and telemetry initialization.

---

## 1. Bootstrap Sequence (`window.tsx`)

The application entry point `app/src/window.tsx` initializes environment settings, external dependencies, system bridges, and background services before mounting the root GPUI component via `@gpuix/react` `render` [app/src/window.tsx:1-39]().

The bootstrap sequence executes synchronously and asynchronously in a strict order:
1. `adoptLoginShell()`: Resolves user login shell environment variables so spawned processes inherit correct paths [app/src/window.tsx:15]().
2. `adoptLanguage()`: Sets the initial UI language from persisted store settings [app/src/window.tsx:16]().
3. `adoptToolchain()`: Discovers external toolchains (like Rizin and Ghidra) [app/src/window.tsx:17]().
4. `startAppBridge()`: Initializes the live IPC bridge server [app/src/window.tsx:18]().
5. `startUpdates()` & `startTelemetry()`: Spawns background routines for update checking and telemetry [app/src/window.tsx:19-20]().
6. Target Preparation: Inspects `process.argv[2]` to determine if a binary or project path was passed via command line, invoking `prepareTarget()` [app/src/window.tsx:22-23]().
7. GPUI Render: Mounts `<Fonts><App /></Fonts>` into a native GPU-accelerated window with configured transparency, window background mode, and traffic light positions [app/src/window.tsx:26-39]().

```mermaid
graph TD
    Start["EntryPoint"] --> AdoptShell["adoptLoginShell()"]
    AdoptShell --> AdoptLang["adoptLanguage()"]
    AdoptLang --> AdoptTool["adoptToolchain()"]
    AdoptTool --> StartBridge["startAppBridge()"]
    StartBridge --> StartServices["startUpdates() & startTelemetry()"]
    StartServices --> CheckArg["process.argv[2] present?"]
    CheckArg -- Yes --> PrepTarget["prepareTarget(initialPath)"]
    CheckArg -- No --> NullTarget["initial = null"]
    PrepTarget --> RenderWindow["render(Fonts(App), WindowConfig)"]
    NullTarget --> RenderWindow
```
*Sources: [app/src/window.tsx:1-39]()*

---

## 2. Screen Routing & Application State (`App.tsx`)

The `App` component acts as the global state container and screen router [app/src/App.tsx:96](). Screen navigation is modeled as a discriminated union `Screen` [app/src/App.tsx:27-31]():

```typescript
type Screen =
  | { readonly kind: "home" }
  | { readonly kind: "settings"; readonly page: Page }
  | { readonly kind: "setup" }
  | { readonly kind: "workbench"; readonly target: Target };
```

### Routing & Overlays
The `Overlay` function renders the active screen based on `Screen.kind`:
- `"home"`: Renders `null` (falling back to the underlying canvas/home screen layout) [app/src/App.tsx:43-44]().
- `"settings"`: Renders `SettingsScreen` [app/src/App.tsx:45-46]().
- `"workbench"`: Renders `Workbench` with the loaded `Target` and chat context [app/src/App.tsx:47-48]().
- `"setup"`: Renders the `Setup` welcome wizard [app/src/App.tsx:49-50]().

Project restoration logic (`lastProject()` and `firstScreen()`) inspects the settings store to determine whether to reopen the most recent binary/app project or start at the home screen [app/src/App.tsx:79-93]().

```mermaid
graph TD
    AppContainer["App()"] --> CheckWelcome["needsWelcome()?"]
    CheckWelcome -- Yes --> SetupScreen["Screen: setup -> Setup"]
    CheckWelcome -- No --> CheckReopened["reopened Target exists?"]
    CheckReopened -- Yes --> WorkbenchScreen["Screen: workbench -> Workbench"]
    CheckReopened -- No --> HomeScreen["Screen: home -> Home"]
    WorkbenchScreen --> OverlaySwitch["Overlay(screen)"]
    SetupScreen --> OverlaySwitch
    HomeScreen --> OverlaySwitch
```
*Sources: [app/src/App.tsx:27-96]()*

---

## 3. Shell Component & Layout Structure (`Shell.tsx`)

The `Shell` component wraps every primary view, establishing the window frame, frosted glass backdrop, side panels, content container, and context menu layers [app/src/Shell.tsx:20-48]().

Key layout responsibilities of `Shell`:
- **Backdrop Tinting**: Computes background color via `glassTint(p, settings.transparency)` or opaque window defaults (`p.win`) when `bare` is true [app/src/Shell.tsx:38]().
- **File Drop Target (`DropContext`)**: Provides a React Context (`DropContext`) to handle drag-and-drop file events across nested layout elements without swallowing drop payloads on solid fills [app/src/Shell.tsx:11-18, 37]().
- **UI Scaling**: Applies scaling modifiers from `UI_SCALE` based on user settings [app/src/Shell.tsx:33]().
- **Content Card**: Renders a rounded, bordered card container (`borderWidth: 1`, `borderRadius: 12`) holding the main view children [app/src/Shell.tsx:35, 40]().
- **Context Menu Layer**: Includes `ContextMenuLayer` globally within the shell tree [app/src/Shell.tsx:44]().

```mermaid
graph TD
    ShellRoot["Shell(side, children, overlay, bare)"] --> DropProvider["DropContext.Provider"]
    DropProvider --> OuterContainer["Window Background Div (glassTint / p.win)"]
    OuterContainer --> SidePanel["side (optional left column)"]
    OuterContainer --> ContentCard["Content Card Container (border, radius, overflow: hidden)"]
    ContentCard --> Children["children"]
    OuterContainer --> Overlay["overlay"]
    OuterContainer --> ContextMenu["ContextMenuLayer"]
```
*Sources: [app/src/Shell.tsx:11-48]()*

---

## 4. Theme Context & Styling (`theme.tsx`)

The theme system (`theme.tsx`) defines color palettes, typography constants, and GPU window blur configurations [app/src/theme.tsx:1-185]().

### Palettes & Appearance
- `Appearance`: Union type supporting `"Dark"`, `"Light"`, and `"System"` [app/src/theme.tsx:15]().
- `DARK` & `LIGHT`: Constant `Palette` objects mapping semantic roles (`win`, `card`, `deep`, `text`, `primary`, syntax highlight tokens) [app/src/theme.tsx:17-109]().
- `paletteFor(appearance)`: Resolves the active palette, querying system dark mode state via `systemIsDark()` if appearance is set to `"System"` [app/src/theme.tsx:144-157]().
- `onGlass(p, transparency)`: Adjusts alpha values and contrast for elements rendered over translucent/frosted windows [app/src/theme.tsx:117-125]().
- `frostRadius(frost)`: Computes window blur blur radius from 0 to 100 [app/src/theme.tsx:137-139]().

### Native Theme Integration
`nativeTheme()` maps Eleven's color palette onto GPUIX's native markdown and code components (`GpuixTheme`), configuring font families, code wash backgrounds, and syntax token colors [app/src/theme.tsx:168-185]().

```mermaid
graph TD
    ThemeCall["paletteFor(appearance)"] --> CheckSystem{"appearance === System?"}
    CheckSystem -- Yes --> SysDark["systemIsDark()"]
    SysDark --> ReturnPalette["Return DARK or LIGHT Palette"]
    CheckSystem -- No --> ReturnPalette
    ReturnPalette --> ContextProvide["ThemeContext.Provider(p, appearance, setAppearance)"]
    ContextProvide --> NativeMap["nativeTheme(p, look, syntax) -> GpuixTheme"]
```
*Sources: [app/src/theme.tsx:1-185]()*

---

## 5. Error Boundary & Telemetry

### Error Boundary
The error boundary component catches runtime rendering exceptions in sub-trees, displaying error details and fallback recovery actions without crashing the entire GPUI process.

```mermaid
graph TD
    RenderError["React Render Exception"] --> CatchBoundary["ErrorBoundary Component"]
    CatchBoundary --> LogError["Capture Error Stack"]
    LogError --> DisplayFallback["Render ErrorCard UI"]
```
*Sources: [app/src/components/ErrorBoundary.tsx]()*

### Telemetry (`telemetry.ts`)
Initialized during the bootstrap sequence (`startTelemetry()`), the telemetry module monitors application health, crash reports, and anonymous usage metrics in production builds [app/src/window.tsx:11, 20]().

```mermaid
graph TD
    StartTel["startTelemetry()"] --> CheckEnv{"Production Mode?"}
    CheckEnv -- Yes --> InitCollector["Initialize Telemetry Collector"]
    InitCollector --> ReportEvents["Dispatch Usage & Error Metrics"]
    CheckEnv -- No --> SkipTel["No-op in Development"]
```
*Sources: [app/src/lib/telemetry.ts](), [app/src/window.tsx:11, 20]()*

---

# Page: Onboarding / Welcome Flow

# Onboarding / Welcome Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/welcome/AgentStep.tsx](app/src/welcome/AgentStep.tsx)
- [app/src/welcome/EngineStep.tsx](app/src/welcome/EngineStep.tsx)
- [app/src/welcome/KeymapStep.tsx](app/src/welcome/KeymapStep.tsx)
- [app/src/welcome/Setup.tsx](app/src/welcome/Setup.tsx)
- [app/src/welcome/SetupParts.tsx](app/src/welcome/SetupParts.tsx)
- [app/src/welcome/SliceDialog.tsx](app/src/welcome/SliceDialog.tsx)
- [app/src/welcome/TryStep.tsx](app/src/welcome/TryStep.tsx)
- [app/src/welcome/agentSetup.ts](app/src/welcome/agentSetup.ts)
- [app/src/welcome/decompiler.ts](app/src/welcome/decompiler.ts)
- [app/src/welcome/engines.ts](app/src/welcome/engines.ts)
- [app/src/welcome/slices.ts](app/src/welcome/slices.ts)
- [app/src/welcome/steps.ts](app/src/welcome/steps.ts)
- [app/src/welcome/strip.ts](app/src/welcome/strip.ts)
- [app/src/welcome/useEngines.ts](app/src/welcome/useEngines.ts)
- [app/tests/ghidra-decompiler.test.ts](app/tests/ghidra-decompiler.test.ts)

</details>



### Purpose and Scope
This page details the implementation of Eleven's first-run onboarding and setup wizard. It covers engine detection and installation (`Rizin`, `Ghidra`, `Java`), ACP agent setup and authentication checks, keymap configuration, the readiness evaluation pipeline (`strip.ts`), the sample app interactive test step (`TryStep.tsx`), and the multi-architecture universal binary slice dialog (`SliceDialog.tsx`).

Sources: `app/src/welcome/Setup.tsx:56-94`, `app/src/welcome/engines.ts:23-71`, `app/src/welcome/SliceDialog.tsx:50-91`

---

## 1. Wizard Shell and Step Routing

The onboarding experience is orchestrated by the `Setup` component (`app/src/welcome/Setup.tsx:56-94`), which manages a multi-step sequence defined in `app/src/welcome/steps.ts:3-12`. The wizard operates within a `Shell` component (`app/src/welcome/Setup.tsx:78`) with a centered scrolling pane and a top `StepNav` indicator (`app/src/welcome/SetupParts.tsx:89-109`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Welcome Wizard"] --> B["Engine Step"]
        B --> C["Agent Step"]
        C --> D["Keymap Step"]
        D --> E["Try It Step"]
    end

    subgraph "Code Entity Space"
        F["Setup.tsx:Setup"] --> G["EngineStep.tsx:EngineStep"]
        G --> H["AgentStep.tsx:AgentStep"]
        H --> I["KeymapStep.tsx:KeymapStep"]
        I --> J["TryStep.tsx:TryStep"]
    end

    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
    E -.-> J
```
Sources: `app/src/welcome/Setup.tsx:56-94`, `app/src/welcome/steps.ts:3-12`, `app/src/welcome/SetupParts.tsx:89-109`

The wizard steps are encapsulated by `StepId`:
* `"engine"`: Detects or installs binary analysis backends (`Rizin`, `Ghidra`, `Java`) [app/src/welcome/engines.ts:23-50]().
* `"agent"`: Selects and configures the default coding assistant agent [app/src/welcome/AgentStep.tsx:85-106]().
* `"keys"`: Configures shortcut presets and optional custom keymap imports [app/src/welcome/KeymapStep.tsx:67-105]().
* `"try"`: Attaches a sample calculator target (`SAMPLE_APP`) to test the composer and background install queue [app/src/welcome/TryStep.tsx:63-123]().

Sources: `app/src/welcome/steps.ts:3-12`, `app/src/welcome/Setup.tsx:56-76`

---

## 2. Engine Detection, Checks, and Installation

The engine subsystem (`app/src/welcome/engines.ts:23-162`) detects local installations of `rizin`, `ghidra`, and `java`. The `useEngines` hook (`app/src/welcome/useEngines.ts:29-53`) coordinates background installation tasks and system path lookups.

```mermaid
graph TD
    subgraph "Detection Engine"
        A["detectEngine(id)"] --> B{"EngineId"}
        B -->|"rizin"| C["rizinPath() / findOnPath()"]
        B -->|"ghidra"| D["ghidraHome() & hasDecompiler()"]
        B -->|"java"| E["jdkHome() & javaCheck()"]
    end

    subgraph "State Resolution"
        C --> F["rowState()"]
        D --> F
        E --> F
        F --> G["Ready / Missing / Installing / Failed"]
    end
```
Sources: `app/src/welcome/engines.ts:85-105`, `app/src/welcome/useEngines.ts:29-53`

### Engine Capabilities & Requirements
* **Rizin**: The default lightweight analysis engine (`38 MB`) [app/src/welcome/engines.ts:47](). Rizin alone is sufficient to satisfy readiness checks (`engineReady`) [app/src/welcome/engines.ts:68-71]().
* **Ghidra 12.1 & Java 21**: Heavier decompilation pipeline (`512 MB` + `196 MB`) [app/src/welcome/engines.ts:48-49](). Ghidra detection requires checking both the installation directory via `ghidraHome()` and validating its decompiler binary via `hasDecompiler()` [app/src/welcome/engines.ts:91-95]().

Background downloads and package manager routines (`brewInstall`, `downloadTo`) continue executing asynchronously even when the user navigates between wizard steps [app/src/welcome/Setup.tsx:55]().

Sources: `app/src/welcome/engines.ts:36-71`, `app/src/welcome/useEngines.ts:29-53`

---

## 3. Agent Setup and Authentication

The agent configuration step (`app/src/welcome/AgentStep.tsx:85-106`) evaluates available ACP agents via `agentStatus()` (`app/src/welcome/agentSetup.ts:73-83`). 

```mermaid
graph TD
    subgraph "Agent Status Pipeline"
        A["AgentEntry"] --> B["agentStatus()"]
        B --> C{"Check Facts"}
        C -->|"Installing"| D["{ kind: 'installing' }"]
        C -->|"Missing Binary"| E["{ kind: 'install' }"]
        C -->|"Auth Required"| F["LOGINS check: signedIn()"]
        F -->|"Not Signed In"| G["{ kind: 'signin' }"]
        F -->|"Ready"| H["{ kind: 'ready' }"]
    end
```
Sources: `app/src/welcome/agentSetup.ts:41-83`, `app/src/welcome/AgentStep.tsx:85-106`

### Authentication Probing
`agentSetup.ts` checks environment variables and credential files in the user's home directory (e.g., `ANTHROPIC_API_KEY`, `.claude.json`, `.openai/codex/auth.json`) to determine if an agent requires sign-in (`LOGINS` map) [app/src/welcome/agentSetup.ts:33-40]. If authentication is missing, clicking `Sign In` invokes `signIn()` which spawns a terminal session running the agent's CLI login command [app/src/welcome/agentSetup.ts:118-122].

Sources: `app/src/welcome/agentSetup.ts:33-132`, `app/src/welcome/AgentStep.tsx:16-37`

---

## 4. Keymap Step

The `KeymapStep` component (`app/src/welcome/KeymapStep.tsx:67-105`) allows users to select a familiar keyboard shortcut layout (e.g., Eleven native, VS Code, IDA Pro, Ghidra, or custom tool profiles) via `useKeyTools()` [app/src/welcome/KeymapStep.tsx:70].

* **Tile Selection**: Renders available keymaps with custom override counts derived from existing configuration files on the device [app/src/welcome/KeymapStep.tsx:16-21].
* **Shortcut Preview**: Displays a grid of command keybindings (`PREVIEW` array) reflecting the active keymap selection [app/src/welcome/KeymapStep.tsx:14,45-54].
* **Custom Import**: If external tool configs are detected, a checkbox allows importing existing user overrides into Eleven's settings store (`update({ keymap, shortcuts })`) [app/src/welcome/KeymapStep.tsx:75-78].

Sources: `app/src/welcome/KeymapStep.tsx:1-105`

---

## 5. Try Step & Readiness Strip

The final wizard step (`TryStep.tsx:63-123`) drops the user into the production chat `Composer` prepopulated with a platform-specific `SAMPLE_APP` target (such as a calculator binary) [app/src/welcome/TryStep.tsx:15,71].

```mermaid
graph TD
    subgraph "Readiness Evaluation"
        A["User Sends Prompt"] --> B{"ready(readiness)"}
        B -->|"False"| C["Queue Prompt (waiting state)"]
        B -->|"True"| D["thread.send(text)"]
        C --> E["stripFor(readiness)"]
        E --> F["Render StripView (Progress / Install Actions)"]
        F --> G["Action Completed -> Unqueue & Send"]
    end
```
Sources: `app/src/welcome/TryStep.tsx:63-88`, `app/src/welcome/strip.ts:41-62`

### The Readiness Strip (`strip.ts`)
If background engine or agent downloads are still running when the user submits an initial query, `stripFor()` evaluates what is missing (`failed`, `missing`, `busy`, or `signin`) [app/src/welcome/strip.ts:41-62]. 
* The composer queues the message (`waiting` state) without dropping it [app/src/welcome/TryStep.tsx:65,83].
* A banner (`StripView`) shows real-time progress percentages or recovery actions (e.g., "Install Engines", "Sign In") [app/src/welcome/TryStep.tsx:23-42,90-110].
* Once `ready(readiness)` evaluates to `true`, the queued message is dispatched automatically [app/src/welcome/TryStep.tsx:75-80].

Sources: `app/src/welcome/TryStep.tsx:63-123`, `app/src/welcome/strip.ts:24-62`

---

## 6. Slice Dialog

When opening a universal binary (containing multiple architecture slices, such as `x86_64` and `arm64`), the analysis engine surfaces an overlay dialog via `SliceOverlay` and `SliceDialog` (`app/src/welcome/SliceDialog.tsx:50-91`).

```mermaid
graph TD
    subgraph "Universal Binary Handling"
        A["Universal File Loaded"] --> B["SlicePrompt Generated"]
        B --> C["SliceOverlay.tsx:SliceOverlay"]
        C --> D["SliceDialog.tsx:SliceDialog"]
        D --> E["User Selects Architecture (SliceRow)"]
        E --> F["Toggle Match This Mac (Checkbox)"]
        F --> G["prompt.open() / prompt.cancel()"]
    end
```
Sources: `app/src/welcome/SliceDialog.tsx:50-91`

### Dialog Components
* `SliceOverlay`: Container bound to the workbench context checking `chat.slicePrompt` [app/src/welcome/SliceDialog.tsx:50-53].
* `SliceDialog`: Modal window rendering architecture options (`SliceRow`), target match checkboxes (`matchThisMac`), and confirmation actions linked to shortcut commands (`confirm`, `dismiss`) [app/src/welcome/SliceDialog.tsx:55-91].

Sources: `app/src/welcome/SliceDialog.tsx:1-91`

---

# Page: Analysis Engines

# Analysis Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/analysis/engines.ts](app/src/analysis/engines.ts)
- [app/src/engine/rea.ts](app/src/engine/rea.ts)
- [app/src/engine/rizin.ts](app/src/engine/rizin.ts)
- [app/src/workbench/export.ts](app/src/workbench/export.ts)
- [app/src/workbench/layout.ts](app/src/workbench/layout.ts)
- [app/src/workbench/model.ts](app/src/workbench/model.ts)
- [app/src/workbench/program.ts](app/src/workbench/program.ts)
- [app/tests/agent-families.test.ts](app/tests/agent-families.test.ts)
- [app/tests/open-preview.test.ts](app/tests/open-preview.test.ts)
- [app/tests/rea-analysis-cache.test.ts](app/tests/rea-analysis-cache.test.ts)
- [app/tests/rea-open.test.ts](app/tests/rea-open.test.ts)

</details>



## Purpose and Scope

Eleven is an agent-first reverse-engineering desktop app that relies on modular analysis backends to parse, disassemble, and decompile target binaries and applications. The analysis engine subsystem bridges the user interface with heavy external analysis engines via the Reverse Engineering Agent (REA) Model Context Protocol (MCP) server or the native `rizin` backend [app/src/analysis/engines.ts:14-16](). Targets are opened, sliced, cached in persistent local storage, and exposed uniformly to the workbench via the `Program` model [app/src/workbench/model.ts:63-100](). 

This page serves as a high-level parent overview of the analysis engine architecture. For granular implementation details, refer to the child pages linked throughout this document.

Diagram: Architecture of Analysis Backends
```mermaid
graph TD
"UIWorkbench"["Workbench (program.ts)"] -->|"select backend"| "EngineRouter"["engines.ts (ENGINES)"]
"EngineRouter" -->|"Rea Backend"| "ReaBridge"["rea.ts (rea)"]
"EngineRouter" -->|"Rizin Backend"| "RizinEngine"["rizin.ts (RizinSession)"]
"ReaBridge" -->|"MCP Protocol"| "REAServer"["REA External Process"]
"RizinEngine" -->|"rzpipe Stdio"| "RizinProcess"["rizin Executable"]
```
Sources: `app/src/analysis/engines.ts:48-58`, `app/src/engine/rea.ts:118-121`, `app/src/engine/rizin.ts:18-30`, `app/src/workbench/program.ts:52-124`

---

## 2.1 REA & MCP Engine Bridge

Eleven communicates with heavy reverse-engineering suites such as Ghidra, Hopper, and IDA through REA, wrapping them in an MCP client-server architecture using `StdioClientTransport` [app/src/engine/rea.ts:4-5](). Engine knobs like timeouts, memory limits, and disabled analyzers are configured via environment dictionaries generated by `reaEnv()` [app/src/engine/rea.ts:103-116](). Progress states are reported asynchronously, and long-running operations are guarded by safe timers [app/src/engine/rea.ts:24-32, 78-87]().

Analysis results, dossiers, and exported decompilations are aggressively cached locally, ensuring subsequent binary openings bypass costly re-analysis [app/tests/rea-analysis-cache.test.ts:22-33](). 

For full details on the `Rea` class, MCP transport layer, tool family selectors, and caching mechanisms, see [REA & MCP Engine Bridge](#2.1).

Sources: `app/src/engine/rea.ts:1-121`, `app/tests/rea-analysis-cache.test.ts:22-33`

---

## 2.2 Binary Formats & Target Detection

Before any binary is passed to an analysis engine, it undergoes target detection and classification. The system parses container headers to identify binary formats (Mach-O, ELF, PE), architectures, Objective-C runtimes, and bundled structures like Apple `.app` bundles or Android APKs [app/tests/agent-families.test.ts:10-40](). Universal binaries are thinned into individual slices, and application assets are unpacked or mapped for resource inspection.

For details on header parsing, target classification, and slice management, see [Binary Formats & Target Detection](#2.2).

Sources: `app/tests/agent-families.test.ts:10-40`

---

## 2.3 Programs, Procedures & Documents

The workbench abstracts disparate engine behaviors into a unified `Program` model [app/src/workbench/model.ts:63-100](). Depending on the active engine and user configuration, targets are instantiated via `loadProgramRea` (Ghidra/REA), `loadProgramRizin` (native rizin backend), or `loadProgramJadx` (Android Java/bytecode decompiler) [app/src/workbench/program.ts:52-127](). Project persistence files (`.eleven`) maintain state across sessions, tracking custom type definitions, byte patches, and user annotations.

Diagram: Target Loading and Engine Dispatch
```mermaid
graph TD
"TargetOpen"["Target Open Request"] -->|"loadProgram"| "Dispatcher"["program.ts (loadProgramRea/Rizin/Jadx)"]
"Dispatcher" -->|"Ghidra / REA"| "LoadRea"["rea.ts (loadProcedures)"]
"Dispatcher" -->|"Rizin Backend"| "LoadRizin"["rizin.ts (rizinFunctions)"]
"Dispatcher" -->|"Jadx Backend"| "LoadJadx"["jadx.ts (openJadx)"]
"LoadRea" --> "ProgramModel"["model.ts (Program)"]
"LoadRizin" --> "ProgramModel"
"LoadJadx" --> "ProgramModel"
```
Sources: `app/src/workbench/program.ts:52-148`, `app/src/workbench/model.ts:63-100`, `app/src/engine/rea.ts:131-132`, `app/src/engine/rizin.ts:127-133`

For details on program model state, procedure loading, rizin execution sessions, and project persistence, see [Programs, Procedures & Documents](#2.3).

Sources: `app/src/workbench/program.ts:52-148`, `app/src/workbench/model.ts:63-100`

---

## 2.4 Toolchain & External Process Management

Eleven manages discovery, version verification, and lifecycle management for external toolchain binaries (such as Node runtimes, Ghidra installations, Rizin executables, and `adb`) [app/src/analysis/engines.ts:37-45](). External processes are spawned and monitored using resilient wrapper utilities, ensuring prompt cleanup and process reaping upon application termination [app/src/engine/rizin.ts:57]().

For details on toolchain path resolution, platform compatibility checks, process supervision, and proxy management, see [Toolchain & External Process Management](#2.4).

Sources: `app/src/engine/rizin.ts:57`, `app/src/analysis/engines.ts:37-45`

---

# Page: REA & MCP Engine Bridge

# REA & MCP Engine Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/agents/models.ts](app/src/agents/models.ts)
- [app/src/engine/ask.ts](app/src/engine/ask.ts)
- [app/src/engine/rea.ts](app/src/engine/rea.ts)
- [app/src/engine/warm.ts](app/src/engine/warm.ts)
- [app/src/workbench/ask/pins.ts](app/src/workbench/ask/pins.ts)
- [app/src/workbench/export.ts](app/src/workbench/export.ts)
- [app/tests/agent-families.test.ts](app/tests/agent-families.test.ts)
- [app/tests/rea-analysis-cache.test.ts](app/tests/rea-analysis-cache.test.ts)
- [app/tests/rea-open.test.ts](app/tests/rea-open.test.ts)

</details>



This page details the **REA (Reverse Engineering Assistant)** and **Model Context Protocol (MCP)** engine bridge subsystem within Eleven (`https://github.com/Zfinix/eleven`). It covers how Eleven spawns, configures, communicates with, and manages external analysis backends (such as Ghidra and JADX) via standard input/output transports, enforces timeouts, handles serial queues, caches analysis results, and executes large-scale exports.

---

## 1. Engine Launch & Transport Architecture

Eleven interfaces with analysis engines by wrapping them inside an MCP client-server architecture. The bridge spawns the REA engine process using Node.js execution streams and communicates through JSON-RPC messages encapsulated over `StdioClientTransport` from the `@modelcontextprotocol/sdk` package.

The `reaLaunch()` function determines whether to execute a bundled JavaScript script via the local node command or execute a standalone binary designated by user settings (`reaPath`) or environment variables (`ELEVEN_REA`) [app/src/engine/rea.ts:58-61](). The transport layer is constructed via `reaTransport()`, which merges environment variables containing analysis knobs and disables stderr logging to prevent protocol corruption [app/src/engine/rea.ts:118-121]().

```mermaid
graph TD
  A["ElevenApplication"] --> B["reaTransport()"]
  B --> C["reaLaunch()"]
  C -->|Node Script| D["nodeCommand()"]
  C -->|Binary| E["reaPath / ELEVEN_REA"]
  B --> F["StdioClientTransport"]
  F --> G["REA MCP Server Process"]
  G --> H["Ghidra / JADX Backend"]

  style A fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
  style G fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for engine transport initialization.*

Sources: [app/src/engine/rea.ts:58-121]()

---

## 2. Timeouts, Serial Queues & Progress Monitoring

Because reverse engineering tasks like binary ingestion and procedure listing can take extended periods, Eleven implements structured timeout calculations, progress feedback listeners, and serial command execution queues.

### Timeout Management
Timeouts are governed by the user's settings (`ghidraTimeout`), mapping human-readable durations to millisecond integers [app/src/engine/rea.ts:19-27](). Callers use `reaCallOptions()` to allocate an additional response grace period (`RESPONSE_GRACE_MS = 5 * 60_000`) on top of the base Ghidra startup/operation timeout [app/src/engine/rea.ts:20-32](). If a timeout or execution failure occurs, `ReaError` captures the error code [app/src/engine/rea.ts:37-41](), and `openProblem()` generates context-aware user advice [app/src/engine/rea.ts:46-51]().

### Progress Reporting
REA reports step changes during binary ingestion (e.g., `open_binary`, `ghidra_startup`, `list_procedures`). The `stepOf()` function translates raw protocol messages into plain-English descriptors [app/src/engine/rea.ts:63-76](), and `onReaStep()` registers listeners to update the UI shell asynchronously [app/src/engine/rea.ts:79-82]().

```mermaid
graph TD
  A["ReaEngineCall"] --> B["ghidraStartupMs()"]
  B --> C["reaCallOptions()"]
  C --> D["StdioClientTransport.send()"]
  D --> E{"Operation Timeout?"}
  E -->|Yes| F["ReaError code: timeout"]
  E -->|No| G["Success / Result"]
  F --> H["openProblem()"]
  H --> I["User Actionable Advice"]

  style A fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Timeout interception and error resolution flow using `ReaError` and `openProblem`.*

Sources: [app/src/engine/rea.ts:19-82](), [app/tests/rea-open.test.ts:20-56]()

---

## 3. Analysis Environment & Engine Knobs

Eleven configures analysis behavior by passing environment variables down to the REA server process via `reaEnv()`. These settings control memory limits, timeouts, cache paths, and disabled analyzers [app/src/engine/rea.ts:103-116]().

| Setting / Variable | Code Reference | Description |
| :--- | :--- | :--- |
| `REA_GHIDRA_STARTUP_TIMEOUT_MS` | [app/src/engine/rea.ts:109]() | Maximum duration permitted for Ghidra workspace import and initial analysis. |
| `REA_JADX_OPERATION_TIMEOUT_MS` | [app/src/engine/rea.ts:110]() | Maximum duration for JADX decompilation operations on APK targets. |
| `GHIDRA_MAXMEM` | [app/src/engine/rea.ts:113]() | Maximum heap allocation limit for the underlying JVM (e.g., `"2G"`, `"4G"`, `"16G"`). |
| `REA_GHIDRA_DISABLED_ANALYZERS` | [app/src/engine/rea.ts:114]() | Comma-separated list of disabled analyzers (e.g., `Demangler Swift`, `Objective-C Message Analyzer`). |
| `REA_GHIDRA_ANALYSIS_CACHE` | [app/src/engine/rea.ts:112]() | Filesystem directory storing cached Ghidra project archives (`.gzf`). |

Sources: [app/src/engine/rea.ts:93-116](), [app/tests/rea-open.test.ts:20-65]()

---

## 4. Analysis Caching & Persistent State

To avoid repetitive decompression and static analysis overhead, Eleven caches processed Ghidra workspaces. When a binary is opened a second time, REA reloads the saved analysis archive (`.gzf`) directly from the cache directory [app/tests/rea-analysis-cache.test.ts:22-31]().

```mermaid
graph TD
  A["BinaryTargetPath"] --> B["rea.listProcedures()"]
  B --> C["Check REA_GHIDRA_ANALYSIS_CACHE"]
  C --> D{"Cached .gzf Exists?"}
  D -->|Yes| E["Restore Workspace Archive"]
  D -->|No| F["Run Full Ghidra Ingestion"]
  F --> G["Write .gzf to Cache"]
  E --> H["Return Procedure List"]
  G --> H

  style A fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Caching workflow for binary analysis archives utilizing `rea.listProcedures()` and persistent `.gzf` files.*

Sources: [app/src/engine/rea.ts:107-112](), [app/tests/rea-analysis-cache.test.ts:22-33]()

---

## 5. Dossier, Pseudocode Caching & Export Pipeline

The export subsystem allows users to export graphs, individual functions, Objective-C inventories, and entire decompiled codebases out of the binary model [app/src/workbench/export.ts:38-133]().

### Batch Decompilation
To prevent memory exhaustion and timeout faults on large binaries, `exportAllPseudocode()` requests decompilation in controlled batches (`DECOMPILE_BATCH = 500`) using the `decompile_all` REA tool call [app/src/workbench/export.ts:86-133](). Manifest index files track incremental progress, allowing exports to resume or stream directly into flat files [app/src/workbench/export.ts:96-133]().

### Objective-C Inventory Generation
`exportObjcInventory()` queries REA via parallel tool requests (`get_objc_classes` and `get_objc_protocols`) and serializes class/protocol address maps into a structured text report [app/src/workbench/export.ts:75-83]().

Sources: [app/src/workbench/export.ts:1-133]()

---

# Page: Binary Formats & Target Detection

# Binary Formats & Target Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [app/src/engine/apk.ts](app/src/engine/apk.ts)
- [app/src/engine/apple.ts](app/src/engine/apple.ts)
- [app/src/engine/binaryInfo.ts](app/src/engine/binaryInfo.ts)
- [app/src/engine/jadx.ts](app/src/engine/jadx.ts)
- [app/src/engine/target.ts](app/src/engine/target.ts)
- [app/src/settings/catalog.ts](app/src/settings/catalog.ts)
- [app/src/settings/store.ts](app/src/settings/store.ts)
- [app/src/workbench/Dock.tsx](app/src/workbench/Dock.tsx)
- [app/src/workbench/ResourceView.tsx](app/src/workbench/ResourceView.tsx)
- [app/tests/android.test.ts](app/tests/android.test.ts)
- [app/tests/apple-bundles.test.ts](app/tests/apple-bundles.test.ts)
- [app/tests/rea-objc.test.ts](app/tests/rea-objc.test.ts)

</details>



## Purpose and Scope

This page details the binary analysis subsystem responsible for identifying, parsing, and normalizing raw files, multi-architecture universal binaries, application bundles, and specialized target formats (such as GPU shaders and machine learning models) into standard execution targets (`Target`) consumable by analysis engines like REA (Ghidra headless) and JADX.

---

## 1. Binary Header Parsing & Format Detection

The core header parsing logic resides in `app/src/engine/binaryInfo.ts`, which inspects the initial bytes of a file (`HEAD_BYTES = 4096`) to determine its structural format (`Mach-O`, `ELF`, `PE`, or generic `File`) and extract underlying architecture slices without executing external tools [app/src/engine/binaryInfo.ts:5-87]().

The function `readBinaryInfo(head: Buffer, fileSize: number)` evaluates magic numbers at offset `0`:
- **Mach-O**: Recognizes fat/universal binaries (`0xcafebabe` and `0xcafebabf`) and thin Mach-O binaries (`0xfeedface`, `0xfeedfacf`, `0xcefaedfe`, `0xcffaedfe`) [app/src/engine/binaryInfo.ts:57-63]().
- **ELF**: Identifies files starting with `\x7fELF` (`0x7f454c46`), subsequently parsing machine bits (`head[5]`) and reading the machine architecture identifier via `ELF_MACHINE` [app/src/engine/binaryInfo.ts:64-67]().
- **PE (Portable Executable)**: Identifies DOS headers (`0x4d5a` / `MZ`), navigates to the PE signature offset at `0x3c`, and maps machine identifiers via `PE_MACHINE` [app/src/engine/binaryInfo.ts:68-71]().

```mermaid
graph TD
  A["binaryInfoOf(path, fileSize)"] --> B["readSync() into head Buffer"]
  B --> C["readBinaryInfo(head, fileSize)"]
  C --> D{"Magic Byte Check"}
  D -->|"0xcafebabe / 0xcafebabf"| E["fatSlices() -> Mach-O Universal"]
  D -->|"0xfeedfac* / 0xfeedface"| F["Single Slice Mach-O"]
  D -->|"0x7f454c46"| G["ELF Binary (ELF_MACHINE lookup)"]
  D -->|"0x4d5a (MZ)"| H["PE Binary (PE_MACHINE lookup)"]
  D -->|"Unknown"| I["Format: File (Empty Slices)"]

  Sources: app/src/engine/binaryInfo.ts:54-85
```

Sources: `app/src/engine/binaryInfo.ts:54-85`

---

## 2. Universal Binaries & Slicing

When Eleven encounters a multi-architecture Mach-O universal binary, `fatSlices(head, wide)` parses the file header table (up to `MAX_FAT_SLICES = 32`) to extract CPU types, subtypes, byte offsets, and slice sizes [app/src/engine/binaryInfo.ts:36-51]().

`prepareTarget()` in `app/src/engine/target.ts` processes these slices. If multiple slices exist, it selects a target architecture—prioritizing host architectures (`HOST_SLICES = ["arm64e", "arm64"]`) or falling back to the first available slice [app/src/engine/target.ts:133-141](). The single-architecture slice is extracted to disk via `thinSlice(executable, slice)`, replicating `lipo -thin` functionality within the application cache (`cache/slices/`) [app/src/engine/target.ts:98-113]().

```mermaid
graph TD
  A["prepareTarget(original)"] --> B["binaryInfoOf(executable)"]
  B --> C{"slices.length > 1?"}
  C -->|Yes| D["Select Host Arch (arm64e/arm64) or fallback"]
  D --> E["thinSlice(executable, slice)"]
  E --> F["Write extracted slice to cache/slices/"]
  F --> G["Return Target object with thin path"]
  C -->|No| H["Return Target object with original executable path"]

  Sources: app/src/engine/binaryInfo.ts:36-51, app/src/engine/target.ts:98-145
```

Sources: `app/src/engine/binaryInfo.ts:36-51`, `app/src/engine/target.ts:98-145`

---

## 3. Objective-C Detection & Optimization Flags

To optimize analysis performance, Eleven inspects Mach-O binaries for Objective-C runtime structures before passing them to the analysis engine [app/src/engine/binaryInfo.ts:98-129](). 

The `hasObjcMessages(path)` function performs the following checks:
1. Reads the Mach-O header and load commands [app/src/engine/binaryInfo.ts:102-107]().
2. Iterates through `LC_SEGMENT_64` load commands to gather section names [app/src/engine/binaryInfo.ts:112-117]().
3. Confirms the presence of Objective-C segments (`__objc_` prefix) and specifically checks for `__objc_stubs` or symbol table entries containing `_objc_msgSend` [app/src/engine/binaryInfo.ts:121-123]().

This detection determines whether Ghidra's Objective-C Message Analyzer should be triggered or bypassed during procedure listing [app/tests/rea-objc.test.ts:19-27]().

Sources: `app/src/engine/binaryInfo.ts:98-129`, `app/tests/rea-objc.test.ts:1-28`

---

## 4. Application Bundles & Platform Containers

Application bundles package binaries alongside metadata, resources, and nested frameworks. `target.ts` and `apple.ts` handle multiple container types:

- **macOS/iOS Bundles (`.app`)**: `contents(app)` locates `Contents/` for desktop apps or evaluates the bundle root directly for iOS applications [app/src/engine/target.ts:44-47](). `bundleExecutable(app)` parses `Info.plist` for `CFBundleExecutable` via `plutil` or regex extraction, falling back to the bundle name [app/src/engine/target.ts:49-76]().
- **Wrapped iPad Apps (`Wrapper/`)**: When iPad apps are installed on Apple Silicon Macs, they reside under a `Wrapper/` directory; `wrapped(app)` resolves the inner `.app` bundle [app/src/engine/target.ts:61-68]().
- **Archives (`.ipa`, `.dmg`)**: `unpackApp()` invokes `unpackIpa()` (extracting the `Payload` directory) or `unpackDmg()` (mounting via `hdiutil`) to expose the underlying `.app` bundle [app/src/engine/target.ts:78-81]().
- **App Store Encryption**: `isAppStoreEncrypted(macho)` inspects Mach-O load commands (`LC_ENCRYPTION_INFO`) to verify whether the binary is encrypted by FairPlay, flagging the target appropriately (`meta`) [app/src/engine/target.ts:115-117]() [app/tests/apple-bundles.test.ts:37-45]().

Sources: `app/src/engine/target.ts:44-117`, `app/tests/apple-bundles.test.ts:1-113`

---

## 5. Android APK & Split Bundles

Android applications and split packages are detected and routed to `jadx` instead of Ghidra [app/tests/android.test.ts:83-90]().

- **Android Code Recognition**: `isAndroidCode(path)` verifies if a file is a raw `.dex` file or a ZIP archive containing `classes.dex` / `classesN.dex` entries [app/src/engine/jadx.ts:90-101]().
- **Split APK Bundles (`.xapk`, `.apks`)**: `unpackBundle(path)` inspects ZIP archives lacking classes directly at the root, extracts component APKs into `cache/bundles/`, and identifies the primary base APK alongside per-ABI split APKs [app/src/engine/apk.ts:45-63]().
- **Resource and Native File Aggregation**: `apkFiles(apk, jadxDir, unpackDir)` indexes decoded `jadx` resources alongside native shared libraries (`lib/<abi>/*.so`) located across the base APK and its splits [app/src/engine/apk.ts:81-100]().

Sources: `app/src/engine/jadx.ts:90-101`, `app/src/engine/apk.ts:45-100`, `app/tests/android.test.ts:1-90`

---

## 6. Target Classification & Pipeline Integration

The output of format detection and bundle unpacking is encapsulated in a unified `Target` structure utilized by workbench loading procedures [app/src/engine/target.ts:15-24]().

```typescript
export type Target = {
  readonly original: string;
  readonly path: string;
  readonly name: string;
  readonly meta: string;
  readonly arch: string;
  readonly kind: TargetKind;
};
```

`kindOf()` classifies targets into distinct operational categories based on file extensions and bundle structures (`TargetKind = "binary" | "app" | "gpu" | "model"`) [app/src/engine/target.ts:13-14] [app/src/engine/target.ts:90-95]():
- **GPU Shaders**: Matches extensions such as `.metallib`, `.spv`, `.air`, `.ptx`, `.cubin`, `.hipfb`, etc.
- **ML Models**: Matches formats such as `.gguf`, `.safetensors`, `.onnx`, `.mlmodelc`, `.tflite`.
- **Binaries & Apps**: Default classification for native executables and application bundles.

Sources: `app/src/engine/target.ts:13-24`, `app/src/engine/target.ts:90-95`

---

# Page: Programs, Procedures & Documents

# Programs, Procedures & Documents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/analysis/engines.ts](app/src/analysis/engines.ts)
- [app/src/engine/document.ts](app/src/engine/document.ts)
- [app/src/engine/elevenFile.ts](app/src/engine/elevenFile.ts)
- [app/src/engine/procedures.ts](app/src/engine/procedures.ts)
- [app/src/engine/rizin.ts](app/src/engine/rizin.ts)
- [app/src/workbench/layout.ts](app/src/workbench/layout.ts)
- [app/src/workbench/model.ts](app/src/workbench/model.ts)
- [app/src/workbench/program.ts](app/src/workbench/program.ts)
- [app/tests/eleven-file.test.ts](app/tests/eleven-file.test.ts)
- [app/tests/open-preview.test.ts](app/tests/open-preview.test.ts)
- [app/tests/procedure-loading.test.ts](app/tests/procedure-loading.test.ts)

</details>



This page details the implementation of Eleven's core analysis abstractions: the runtime `Program` model, procedure discovery and caching, the native `rizin` analysis backend, and the `.eleven` project file format specification.

---

## 1. Program State & The Workbench Model

The workbench represents any open binary through the `Program` type [app/src/workbench/model.ts:64-100](). This structure acts as a unified interface bridging different binary analysis engines (Ghidra, Rizin, Jadx, and REA-backed providers) to the user interface.

```mermaid
graph TD
  UserInterface["User Interface / Workbench"] -->|"Queries Code/Refs"| ProgramModel["Program Type (app/src/workbench/model.ts)"]
  ProgramModel -->|"Rizin Engine"| RizinBackend["RizinSession (app/src/engine/rizin.ts)"]
  ProgramModel -->|"REA Proxy"| ReaBackend["rea (app/src/engine/rea.ts)"]
  ProgramModel -->|"Jadx Decompiler"| JadxBackend["openJadx (app/src/engine/jadx.ts)"]

  subgraph "Code Entity Space"
    ProgramModel
    RizinBackend
    ReaBackend
    JadxBackend
  end

  subgraph "Natural Language Space"
    UserInterface
  end

  style UserInterface fill:#none,stroke:#333,stroke-width:2px
  style ProgramModel fill:#none,stroke:#333,stroke-width:2px
  style RizinBackend fill:#none,stroke:#333,stroke-width:2px
  style ReaBackend fill:#none,stroke:#333,stroke-width:2px
  style JadxBackend fill:#none,stroke:#333,stroke-width:2px
```
*Diagram 1: Bridging Natural Language workbench requests to analysis engine implementations.*

Sources: [app/src/workbench/model.ts:64-100](), [app/src/workbench/program.ts:52-124]()

---

## 2. Procedure Loading & Caching

Procedure discovery resolves entry points and function boundaries for a target binary. The function `loadProcedures` [app/src/engine/procedures.ts:54-64]() coordinates loading either from the shared cache (`ghidra/procedures.json`) or directly from the REA provider.

```mermaid
graph TD
  CallLoad["loadProcedures(path, sha256)"] --> CheckMap["Check loading Map"]
  CheckMap -->|Exists| ReturnPending["Return pending Promise"]
  CheckMap -->|Miss| ReadCache["readCachedText(procedures.json)"]
  ReadCache -->|Hit| ParseCache["Parse cached JSON procedures"]
  ReadCache -->|Miss| ReaList["rea.listProcedures(path)"]
  ReaList --> WriteCache["Write procedures.json cache"]
  WriteCache --> ReturnProcs["Return procedures array"]

  style CallLoad fill:#none,stroke:#333,stroke-width:2px
  style CheckMap fill:#none,stroke:#333,stroke-width:2px
  style ReturnPending fill:#none,stroke:#333,stroke-width:2px
  style ReadCache fill:#none,stroke:#333,stroke-width:2px
  style ParseCache fill:#none,stroke:#333,stroke-width:2px
  style ReaList fill:#none,stroke:#333,stroke-width:2px
  style WriteCache fill:#none,stroke:#333,stroke-width:2px
  style ReturnProcs fill:#none,stroke:#333,stroke-width:2px
```
*Diagram 2: Procedure loading and deduplication workflow.*

Concurrent requests for the same binary hash share a single promise via the static `loading` map [app/src/engine/procedures.ts:15-15](), preventing redundant REA calls. The helper `entryProcedure` [app/src/engine/procedures.ts:75-78]() selects the primary execution entry point by scanning for known symbols like `main`, `_main`, `start`, or `_start`.

Sources: [app/src/engine/procedures.ts:1-78](), [app/tests/procedure-loading.test.ts:15-36]()

---

## 3. The Rizin Native Engine

The native analysis engine uses a long-lived `RizinSession` class [app/src/engine/rizin.ts:18-52]() communicating over the `rzpipe` protocol. Instead of spawning short-lived command processes, a single background process analyzes the binary once and streams NUL-terminated JSON or text replies.

```mermaid
graph TD
  Start["RizinSession constructor"] --> SpawnProc["start(rizinProgram, -q0, path)"]
  SpawnProc --> ListenStdout["Stdout data handler receive()"]
  ListenStdout --> ParseNul["Split by NUL byte"]
  ParseNul --> ResolveWaiter["Shift waiter queue and resolve"]
  CmdCall["cmd(command)"] --> WaitReady["await this.ready"]
  WaitReady --> WriteStdin["Write command to stdin"]
  WriteStdin --> PushWaiter["Push resolver to waiters"]

  style Start fill:#none,stroke:#333,stroke-width:2px
  style SpawnProc fill:#none,stroke:#333,stroke-width:2px
  style ListenStdout fill:#none,stroke:#333,stroke-width:2px
  style ParseNul fill:#none,stroke:#333,stroke-width:2px
  style ResolveWaiter fill:#none,stroke:#333,stroke-width:2px
  style CmdCall fill:#none,stroke:#333,stroke-width:2px
  style WaitReady fill:#none,stroke:#333,stroke-width:2px
  style WriteStdin fill:#none,stroke:#333,stroke-width:2px
  style PushWaiter fill:#none,stroke:#333,stroke-width:2px
```
*Diagram 3: RizinSession command-response architecture.*

When a session initializes, it executes analysis via `aaa` (or `aa` for quick previews) [app/src/engine/rizin.ts:82-96]() and replays any user-saved type redefinitions using `rizinTypeCommands`.

Sources: [app/src/engine/rizin.ts:1-105]()

---

## 4. Document Model & `.eleven` Project File Format

Project persistence is implemented via `.eleven` files [app/src/engine/document.ts:20-20](). An `.eleven` file is a custom archive format containing binary data, project metadata, analysis caches, and chat transcripts.

### File Header and Manifest Structure

Files begin with a magic byte sequence followed by a container version number and a JSON manifest length prefix [app/src/engine/elevenFile.ts:9-30]().

| Offset | Size | Field | Description |
|---|---|---|---|
| 0 | 6 bytes | `MAGIC` | Ascii characters `E, L, E, V, I, N` (`0x45, 0x4c, 0x45, 0x56, 0x45, 0x4e`) |
| 6 | 1 byte | Reserved / Null | `0x00` |
| 7 | 1 byte | Format Version | `0x01` (`FORMAT = 1`) |
| 8 | 4 bytes | Manifest Length | Little-endian `uint32` specifying JSON manifest size |
| 12 | Variable | Manifest JSON | Metadata and entry table of contents (`Manifest`) |
| After | Variable | Compressed Blobs | Individually zstd-compressed data parts |

Sources: [app/src/engine/elevenFile.ts:9-30](), [app/tests/eleven-file.test.ts:89-105]()

### Save and Open Pipeline

Saving a document packs four core components sequentially using `SerialQueue` to prevent concurrent write collisions [app/src/engine/document.ts:28-108]():
1. `project.json` — User annotations, renamed functions, and custom types.
2. `chats.json` — Associated AI agent conversation threads.
3. `cache.json` — Decompiled pseudocode and analysis cache files.
4. `binary` — The raw target binary (compressed at level 3 for optimal performance).

Atomic writes occur via a temporary `.saving` file suffix before renaming over the target path [app/src/engine/elevenFile.ts:98-108]().

Sources: [app/src/engine/document.ts:92-108](), [app/src/engine/elevenFile.ts:98-108]()

---

# Page: Toolchain & External Process Management

# Toolchain & External Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/bun.lock](app/bun.lock)
- [app/src/bridge/reaProxy.ts](app/src/bridge/reaProxy.ts)
- [app/src/engine/toolchain.ts](app/src/engine/toolchain.ts)
- [app/src/gpu/live.ts](app/src/gpu/live.ts)
- [app/src/gpu/models/pickle.ts](app/src/gpu/models/pickle.ts)
- [app/src/lib/platform.ts](app/src/lib/platform.ts)
- [app/src/lib/process.ts](app/src/lib/process.ts)
- [app/src/lib/reaper.ts](app/src/lib/reaper.ts)
- [app/src/lib/version.ts](app/src/lib/version.ts)
- [app/src/settings/actions.ts](app/src/settings/actions.ts)
- [app/src/welcome/checks.ts](app/src/welcome/checks.ts)
- [app/src/welcome/files.ts](app/src/welcome/files.ts)
- [app/src/workbench/Details.tsx](app/src/workbench/Details.tsx)
- [app/tests/fixtures/processOwner.ts](app/tests/fixtures/processOwner.ts)
- [app/tests/os-compat.test.ts](app/tests/os-compat.test.ts)
- [app/tests/process-cleanup.test.ts](app/tests/process-cleanup.test.ts)

</details>



## Purpose & Scope
This section covers the discovery, validation, and execution lifecycle of external dependencies required by Eleven. This includes locating external binary analysis engines (Ghidra, Rizin, REA), runtime environments (Java JDK, Node.js, Npx), cross-platform process spawning (`run`, `start`), process reaping via background watchdogs, and the Model Context Protocol (MCP) REA proxy bridge.

Sources: `[app/src/engine/toolchain.ts](), [app/src/lib/process.ts](), [app/src/lib/reaper.ts](), [app/src/bridge/reaProxy.ts]()`

---

## Toolchain Discovery & Version Checks
Eleven scans standard system directories, bundle application resources, and environment overrides to discover required toolchains.

- **Ghidra**: Located via `findGhidra()` [app/src/engine/toolchain.ts:64-66] scanning `GHIDRA_PARENTS` [app/src/engine/toolchain.ts:19-28] and checking for `ANALYZE_HEADLESS` [app/src/lib/platform:6] in `support/` subfolders [app/src/engine/toolchain.ts:61]. Version extraction is handled by `ghidraVersion()` [app/src/engine/toolchain.ts:49-51] reading `application.properties`.
- **Java JDK**: Discovered via `findJdk()` [app/src/engine/toolchain.ts:68-71] utilizing globs defined by `jdkLocations()` [app/src/engine/toolchain.ts:30]. Version validation checks the `release` file via `jdkVersion()` [app/src/engine/toolchain.ts:54-56], enforcing Java 21 or newer [app/src/welcome/checks.ts:13].
- **REA (Reverse Engineering Assistant)**: Located via `findRea()` [app/src/engine/toolchain.ts:141-145] which checks bundled scripts in resources or validates major version checks via `reaMajor()` [app/src/engine/toolchain.ts:132-138] against `MIN_REA_MAJOR` [app/src/engine/toolchain.ts:124].
- **Rizin**: Located via `findRizin()` [app/src/engine/toolchain.ts:89-91] searching internal application resources and standard system paths (`/opt/homebrew/bin/rizin`, `/usr/bin/rizin`).

```mermaid
graph TD
    subcode["Toolchain Discovery Code Entities"]
        FG["findGhidra()"] --> GH["ghidraVersion()"]
        FJ["findJdk()"] --> JV["jdkVersion()"]
        FR["findRea()"] --> RM["reaMajor()"]
        FRZ["findRizin()"]
    end
    
    style subcode fill:none,stroke:#333,stroke-width:2px
```
*Sources: `[app/src/engine/toolchain.ts:15-145](), [app/src/welcome/checks.ts:40-88]()`*

Sources: `[app/src/engine/toolchain.ts](), [app/src/welcome/checks.ts]()`

---

## OS Compatibility & Platform-Specific Launching
Process execution abstracts operating system differences, ensuring hidden console windows on Windows, proper quoting for batch files, and signal propagation.

- **Hidden Windows**: All spawn and execution calls inject `{ windowsHide: true }` via `HIDDEN` [app/src/lib/process.ts:7] to prevent unwanted console windows from spawning.
- **Batch Quoting & Launch Lines**: Bun cannot directly execute `.cmd` or `.bat` files on Windows. The `launchLine()` function [app/src/lib/process.ts:22-25] inspects targets, rewriting them through `cmd.exe` with arguments escaped via `quoteForCmd()` [app/src/lib/process.ts:16-19] to handle metacharacters and path spaces securely.
- **Npx Compatibility**: `npxCommand()` [app/src/engine/toolchain.ts:108-113] handles Windows command resolution by invoking `npx-cli.js` directly through Node when `.cmd` wrappers fail or since CVE-2024-27980 restrictions [app/src/engine/toolchain.ts:95-105].

```mermaid
graph TD
    subproc["Process & Launch Space"]
        LL["launchLine()"] --> QC["quoteForCmd()"]
        QC --> RN["run() / start()"]
        RN --> HID["HIDDEN (windowsHide)"]
    end

    style subproc fill:none,stroke:#333,stroke-width:2px
```
*Sources: `[app/src/lib/process.ts:7-60](), [app/tests/os-compat.test.ts:35-62]()`*

Sources: `[app/src/lib/process.ts](), [app/tests/os-compat.test.ts]()`

---

## Process Lifecycle & The Reaper Architecture
To prevent orphaned background processes (such as decompilers, MCP servers, or analysis workers) when Eleven terminates abnormally or force-quits, a background shell watchdog tracks spawned PIDs.

- **Process Registration**: Functions like `run()`, `start()`, and `startWith()` register spawned child processes using `tieChild()` [app/src/lib/process.ts:31, 39, 52, 59].
- **Reaper Shell Script**: `reaper.ts` spins up a detached background shell loop (`SCRIPT`) reading `+pid` and `-pid` lines over a pipe [app/src/lib/reaper.ts:7-25]. If the main process dies, the pipe closes, and the reaper recursively traverses process trees (`tree()`) [app/src/lib/reaper.ts:18], issuing `SIGTERM` followed by `SIGKILL` after a 2-second grace period [app/src/lib/reaper.ts:21-23].
- **Windows Cleanup**: On Windows platforms, `stop()` uses `taskkill /pid <pid> /T /F` to terminate process trees recursively [app/src/lib/process.ts:63-67].

```mermaid
graph TD
    subreaper["Process Reaper Space"]
        TIE["tie() / tieChild()"] --> PIPE["stdin (+pid / -pid)"]
        PIPE --> SCR["SCRIPT (Detached Shell)"]
        SCR --> TR["tree() (pgrep -P)"]
        TR --> KIL["kill -TERM / -KILL"]
    end

    style subreaper fill:none,stroke:#333,stroke-width:2px
```
*Sources: `[app/src/lib/reaper.ts:7-62](), [app/src/lib/process.ts:62-69]()`*

Sources: `[app/src/lib/reaper.ts](), [app/src/lib/process.ts]()`

---

## REA Proxy (Model Context Protocol Bridge)
The REA proxy (`runReaProxy()`) sits between external AI agents and the underlying REA (Reverse Engineering Assistant) MCP server [app/src/bridge/reaProxy.ts:31-70].

- **Proxy Responsibilities**: It establishes an MCP client transport to REA and exposes an MCP server to connected agents [app/src/bridge/reaProxy.ts:33-41].
- **Tool Interception**: It filters out destructive tools defined in `ELEVEN_OWNED` (such as renaming functions, setting comments, or modifying bookmarks directly via REA) and replaces them with structured refusals directing agents to use Eleven's local project modification tools [app/src/bridge/reaProxy.ts:12-24, 42-45].
- **Privacy & Progress Handling**: Output streams pass through `hidePaths()` to scrub sensitive local filesystem markers [app/src/bridge/reaProxy.ts:57-58], and progress tokens are forwarded upstream via notifications [app/src/bridge/reaProxy.ts:49-56].

Sources: `[app/src/bridge/reaProxy.ts](), [app/src/engine/rea.ts]()`

---

# Page: Workbench

# Workbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/icons/spark.svg](app/assets/icons/spark.svg)
- [app/src/chat/CommandPalette.tsx](app/src/chat/CommandPalette.tsx)
- [app/src/chat/ContextRing.tsx](app/src/chat/ContextRing.tsx)
- [app/src/chat/MentionPicker.tsx](app/src/chat/MentionPicker.tsx)
- [app/src/chat/Sources.tsx](app/src/chat/Sources.tsx)
- [app/src/chat/favicon.ts](app/src/chat/favicon.ts)
- [app/src/chat/useChat.ts](app/src/chat/useChat.ts)
- [app/src/lib/pick.ts](app/src/lib/pick.ts)
- [app/src/workbench/Pane.tsx](app/src/workbench/Pane.tsx)
- [app/src/workbench/Workbench.tsx](app/src/workbench/Workbench.tsx)
- [app/src/workbench/sidebar/Sections.tsx](app/src/workbench/sidebar/Sections.tsx)
- [app/src/workbench/useDocument.ts](app/src/workbench/useDocument.ts)
- [app/tests/project-window.test.tsx](app/tests/project-window.test.tsx)

</details>



The Workbench is the central analysis workspace of Eleven, serving as an agent-first reverse-engineering desktop environment built with React on GPUI [app/src/workbench/Workbench.tsx:1-50](). It coordinates multi-pane layouts, interactive sidebars, code rendering engines, control flow graphs, annotation transaction logs, and live debugging bridges into a cohesive user interface.

```mermaid
graph TD
  sub5[""Natural Language Space: Core Workbench System""]
  sub6[""Code Entity Space: Implementation Files""]
  
  sub5 --> sub6
  
  WorkbenchContainer[""Workbench Root Container""] --> WorkbenchTs[""app/src/workbench/Workbench.tsx""]
  LayoutAndPanes[""Layout, Panes & Docks""] --> PaneTs[""app/src/workbench/Pane.tsx""]
  SidebarNav[""Sidebar & Navigation""] --> SectionsTs[""app/src/workbench/sidebar/Sections.tsx""]
  CodeRendering[""Code Views & Rendering""] --> ListingTs[""app/src/workbench/Listing.tsx""]
  GraphsAndWalks[""Graphs & Walks""] --> GraphTs[""app/src/workbench/Graph.tsx""]
  AnnotationsEdits[""Annotations & Edits""] --> AnnotateTs[""app/src/workbench/Annotate.tsx""]
  DebuggingDAP[""Debugging (LLDB/DAP)""] --> DebugViewTs[""app/src/workbench/DebugView.tsx""]
  
  WorkbenchTs -.-> PaneTs
  WorkbenchTs -.-> SectionsTs
  WorkbenchTs -.-> ListingTs
  WorkbenchTs -.-> GraphTs
  WorkbenchTs -.-> AnnotateTs
  WorkbenchTs -.-> DebugViewTs

  style WorkbenchContainer fill:none
  style LayoutAndPanes fill:none
  style SidebarNav fill:none
  style CodeRendering fill:none
  style GraphsAndWalks fill:none
  style AnnotationsEdits fill:none
  style DebuggingDAP fill:none
  style WorkbenchTs fill:none
  style PaneTs fill:none
  style SectionsTs fill:none
  style ListingTs fill:none
  style GraphTs fill:none
  style AnnotateTs fill:none
  style DebugViewTs fill:none
```
Sources: [app/src/workbench/Workbench.tsx:1-148](), [app/src/workbench/Pane.tsx:1-48](), [app/src/workbench/sidebar/Sections.tsx:1-41]()

---

## 3.1 Layout, Panes & Docks

The workbench layout engine manages split panes, tab bars, headers, status bars, and dockable tools [app/src/workbench/Workbench.tsx:28-44](). Handled via a pane tree structure (`PaneTree`, `TreePath`), users can split views horizontally or vertically, navigate through a tab hierarchy, and interact with window-level menu actions [app/src/workbench/Workbench.tsx:33-40]().

For details, see [Layout, Panes & Docks](#3.1).
Sources: [app/src/workbench/Workbench.tsx:28-44]()

---

## 3.2 Sidebar & Navigation

The sidebar provides hierarchical resource exploration, function and module listings, thread management, and quick navigation filters [app/src/workbench/sidebar/Sections.tsx:18-81](). It houses user workspaces, recent AI agent chat logs, and specialized indexes for project artifacts [app/src/workbench/sidebar/Sections.tsx:18-60]().

For details, see [Sidebar & Navigation](#3.2).
Sources: [app/src/workbench/sidebar/Sections.tsx:18-81]()

---

## 3.3 Code Views & Rendering

Code views handle the display of disassembled instructions, high-level decompiled pseudocode, source reconstructions, and diff comparisons [app/src/workbench/Pane.tsx:36-47](). They incorporate line-cell computations, syntax highlighting, and integrated finding panels to inspect program routines [app/src/workbench/Pane.tsx:105-124]().

For details, see [Code Views & Rendering](#3.3).
Sources: [app/src/workbench/Pane.tsx:36-47]()

---

## 3.4 Graphs, Walks & Kernel Bar

Control Flow Graph (CFG) construction and rendering allow visual analysis of function blocks [app/src/workbench/Pane.tsx:39](). The walk engine and kernel bar provide interactive navigation primitives and inline conversational threads associated with specific execution paths [app/src/workbench/Workbench.tsx:48]().

For details, see [Graphs, Walks & Kernel Bar](#3.4).
Sources: [app/src/workbench/Workbench.tsx:48](), [app/src/workbench/Pane.tsx:39]()

---

## 3.5 Edits, Patches, Annotations & Suggestions

Annotations, variable renamings, comments, and binary byte patches are tracked through an append-only transaction log (`edits.ts`) [app/src/workbench/Workbench.tsx:15-19](). Project persistence manages saving state and modifications back to `.eleven` project files [app/src/workbench/useDocument.ts:46-81]().

For details, see [Edits, Patches, Annotations & Suggestions](#3.5).
Sources: [app/src/workbench/Workbench.tsx:15-19](), [app/src/workbench/useDocument.ts:46-81]()

---

## 3.6 Debugging (LLDB/DAP)

The debugging subsystem integrates the Debug Adapter Protocol (`dap.ts`) to manage live process execution, breakpoints, stack frame inspections, and variable evaluations directly within workbench panels [app/src/workbench/Pane.tsx:14]().

For details, see [Debugging (LLDB/DAP)](#3.6).
Sources: [app/src/workbench/Pane.tsx:14]()

---

```mermaid
graph TD
  sub7[""Natural Language Space: Analysis Pipeline""]
  sub8[""Code Entity Space: Engine & Program Modules""]
  
  sub7 --> sub8
  
  TargetLoading[""Binary Target Preparation""] --> TargetTs[""app/src/engine/target.ts""]
  ProgramParsing[""Program & Procedure Loading""] --> ProgramTs[""app/src/workbench/program.ts""]
  DocumentPersist[""Project Persistence & Edits""] --> DocumentTs[""app/src/workbench/useDocument.ts""]
  
  TargetTs -.-> ProgramTs
  ProgramTs -.-> DocumentTs

  style TargetLoading fill:none
  style ProgramParsing fill:none
  style DocumentPersist fill:none
  style TargetTs fill:none
  style ProgramTs fill:none
  style DocumentTs fill:none
```
Sources: [app/src/workbench/program.ts:39-40](), [app/src/workbench/useDocument.ts:46-81]()

---

# Page: Layout, Panes & Docks

# Layout, Panes & Docks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/icons/spark.svg](app/assets/icons/spark.svg)
- [app/src/chat/CommandPalette.tsx](app/src/chat/CommandPalette.tsx)
- [app/src/chat/ContextRing.tsx](app/src/chat/ContextRing.tsx)
- [app/src/chat/MentionPicker.tsx](app/src/chat/MentionPicker.tsx)
- [app/src/chat/Sources.tsx](app/src/chat/Sources.tsx)
- [app/src/chat/favicon.ts](app/src/chat/favicon.ts)
- [app/src/chat/useChat.ts](app/src/chat/useChat.ts)
- [app/src/gpu/types.ts](app/src/gpu/types.ts)
- [app/src/lib/pick.ts](app/src/lib/pick.ts)
- [app/src/workbench/AgentPanel.tsx](app/src/workbench/AgentPanel.tsx)
- [app/src/workbench/GpuTabs.tsx](app/src/workbench/GpuTabs.tsx)
- [app/src/workbench/Header.tsx](app/src/workbench/Header.tsx)
- [app/src/workbench/MenuActions.tsx](app/src/workbench/MenuActions.tsx)
- [app/src/workbench/Pane.tsx](app/src/workbench/Pane.tsx)
- [app/src/workbench/Resize.tsx](app/src/workbench/Resize.tsx)
- [app/src/workbench/StatusBar.tsx](app/src/workbench/StatusBar.tsx)
- [app/src/workbench/Workbench.tsx](app/src/workbench/Workbench.tsx)
- [app/src/workbench/dockOrder.ts](app/src/workbench/dockOrder.ts)
- [app/src/workbench/sidebar/ModelSections.tsx](app/src/workbench/sidebar/ModelSections.tsx)
- [app/src/workbench/sidebar/Sections.tsx](app/src/workbench/sidebar/Sections.tsx)
- [app/src/workbench/useDocument.ts](app/src/workbench/useDocument.ts)
- [app/tests/project-window.test.tsx](app/tests/project-window.test.tsx)

</details>



## Purpose and Scope

This page details the implementation of the primary analysis workspace layout in Eleven, anchored by `Workbench.tsx`. It covers the composition of panes, docking systems, pane resizing, tab management (`TabBar`), navigation headers (`Header`), status bars (`StatusBar`), and the integration of menus and shortcut actions.

---

## 1. Workbench Composition & Root State

The workbench acts as the central hub once a binary or target is selected. Root composition is managed inside `app/src/workbench/Workbench.tsx`, which coordinates asynchronous binary opening, thread-specific tab restoration, shortcut registration, and layout tree maintenance.

When a target is loaded, `useProgram` manages its asynchronous initialization state, handling previews and full decompilation or analysis pipelines:

```typescript
function useProgram(target: Target): Opening
```
*(See `app/src/workbench/Workbench.tsx:73-104`)*

The hook sets up an opening lifecycle state containing the target binary model (`Program`), error conditions (`OpenProblem`), and load duration timers.

Thread tabs are isolated per ACP agent chat session via `useThreadTabs`, ensuring that switching chat threads swaps the active workbench layout and open tabs back into context:

```typescript
function useThreadTabs(wb: WorkbenchState, threadId: string, started: boolean, program: Program): void
```
*(See `app/src/workbench/Workbench.tsx:107-124`)*

Global keyboard shortcuts and command palette bindings within the workbench are registered via `useWorkbenchCommands`, exposing mappings for search (`palette`, `goto`), navigation (`back`, `forward`), view modes (`graph`, `pseudo`), and pane splitting (`split`, `splitDown`).

### Diagram: Workbench Component Architecture

```mermaid
graph TD
    WB["Workbench.tsx"] --> SH["Shell.tsx"]
    WB --> HD["Header.tsx"]
    WB --> PN["Pane.tsx"]
    WB --> DC["Dock.tsx"]
    WB --> SB["StatusBar.tsx"]
    
    WB --> UP["useProgram"]:::code
    WB --> UT["useThreadTabs"]:::code
    WB --> UC["useWorkbenchCommands"]:::code

    classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
```
**Sources:** `app/src/workbench/Workbench.tsx:1-148`

---

## 2. Panes, Tabs & View Modes

Each pane displays a collection of tabs via `TabBar.tsx` and renders active code views or asset inspections via `Pane.tsx`. 

`Pane.tsx` supports multiple presentation modes (`CodeMode`), dynamically switching between assembly listings (`asm`), pseudocode (`pseudo`), control flow graphs (`graph`), and raw hex dumps (`hex`). For Android targets parsed via `jadx` and `apktool`, `DALVIK_MODES` replaces these with Smali and Java view options:

```typescript
const MODES: readonly Mode[] = [
  { mode: "asm", label: "workbench.chrome.listing", icon: "assembly", tip: "workbench.chrome.tip.listing" },
  { mode: "pseudo", label: "workbench.chrome.mode.pseudo", icon: "pseudocode", tip: "workbench.chrome.tip.pseudo" },
  { mode: "graph", label: "workbench.chrome.mode.graph", icon: "graph", tip: "workbench.chrome.tip.graph" },
  { mode: "hex", label: "workbench.chrome.mode.hex", icon: "hex", tip: "workbench.chrome.tip.hex" },
];
```
*(See `app/src/workbench/Pane.tsx:36-41`)*

The `LanguagePicker` component allows switching the decompiled language output format (e.g., C, C++, Rust, Go, Python, Swift, Java) through context menus mapped against `CODE_LANGUAGES`:

```typescript
function LanguagePicker(): ReactElement
```
*(See `app/src/workbench/Pane.tsx:62-78`)*

Address navigation and quick-jumping within panes are handled by the `GoTo` component, supporting symbol resolution or explicit hexadecimal offsets:

```typescript
function GoTo({ addr }: { readonly addr: string }): ReactElement
```
*(See `app/src/workbench/Pane.tsx:84-103`)*

### Diagram: Natural Language to Code Entity Space — Pane & View Routing

```mermaid
graph TD
    UserQuery[""User Types Address / Symbol""] --> GoToComp[""GoTo function in Pane.tsx""]
    GoToComp --> AddrCheck{{"/^(0x)?[0-9a-f]+$/i.test(text)"}}
    AddrCheck -->|Match| GoToExec[""goTo(bench, addr) Action""]
    AddrCheck -->|No Match| NamedCheck[""bench.addrOf(text)""]
    NamedCheck --> OpenFn[""bench.openFn(named, false)""]
    
    ViewSelect[""View Mode Selection""] --> ModeBar[""ModeBar function in Pane.tsx""]
    ModeBar --> SetView[""wb.setView(pane, m.mode)""]
    SetView --> RenderPane[""Pane.tsx View Switcher""]

    classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
```
**Sources:** `app/src/workbench/Pane.tsx:84-124`

---

## 3. Layout Splitting, Resizing & Docks

Panes are organized inside a split-pane tree model managed by `paneTree.ts`. Resizing boundaries between panes are rendered via `PaneDivider` and interactive overlays via `ResizeOverlay`, constrained by `MIN_PANE` dimensions:

```typescript
export const MIN_PANE = 160;
```
*(See `app/src/workbench/Resize.tsx:1-38`)*

Dock state persistence across sessions is handled by `dockOrder.ts`, which serializes and loads user arrangement configurations through `loadDocks` and `saveDocks`:

```typescript
export function loadDocks(): string[]
export function saveDocks(order: string[]): void
```
*(See `app/src/workbench/dockOrder.ts:1-25`)*

Secondary workspace tools, auxiliary inspectors, and terminal drawers are hosted via `Dock.tsx` and `BottomDock` in `Tools.tsx`, offering resizable panels anchored to the edges of the workbench layout.

### Sources: `app/src/workbench/Resize.tsx:1-40`, `app/src/workbench/dockOrder.ts:1-25`, `app/src/workbench/Tools.tsx:1-35`

---

## 4. Navigation, Headers & Status

The top-level workbench header (`Header.tsx`) hosts project indicators, agent state summaries, thread selectors, and tool drawer toggle buttons. 

The status bar (`StatusBar.tsx`) renders background operation feedback, active architecture targets, file offsets, and real-time analysis worker states.

Menu registration and integration with native or custom menu bars are handled by `MenuActions.tsx`, which exposes file export options, pseudocode generation, assembly dumps, object inventory listings, patch file serialization, and sidebar visibility toggles:

```typescript
export function MenuActions(): null
```
*(See `app/src/workbench/MenuActions.tsx:9-30`)*

### Diagram: Natural Language to Code Entity Space — Menu & Action Dispatch

```mermaid
graph TD
    MenuClick[""User Selects Export / View Action""] --> MenuActionsComp[""MenuActions function in MenuActions.tsx""]
    MenuActionsComp --> ActionMap[""useMenuAction bindings""]
    
    ActionMap -->|exportPseudocode| ExportFn[""exportFunction(program, focusAddr, 'pseudo', nameOf)""]
    ActionMap -->|exportAllPseudocode| ExportAll[""exportAllPseudocode(program)""]
    ActionMap -->|compare| Compare[""openCompare Action""]
    ActionMap -->|sidebar| ToggleSidebar[""wb.patch({ sidebarOpen })""]

    classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
```
**Sources:** `app/src/workbench/MenuActions.tsx:1-30`, `app/src/workbench/Header.tsx:1-50`, `app/src/workbench/StatusBar.tsx:1-40`

---

# Page: Sidebar & Navigation

# Sidebar & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/home/Sidebar.tsx](app/src/home/Sidebar.tsx)
- [app/src/settings/Nav.tsx](app/src/settings/Nav.tsx)
- [app/src/workbench/Nav.tsx](app/src/workbench/Nav.tsx)
- [app/src/workbench/sidebar/Footer.tsx](app/src/workbench/sidebar/Footer.tsx)
- [app/src/workbench/sidebar/Functions.tsx](app/src/workbench/sidebar/Functions.tsx)
- [app/src/workbench/sidebar/Resources.tsx](app/src/workbench/sidebar/Resources.tsx)
- [app/src/workbench/sidebar/functionModules.ts](app/src/workbench/sidebar/functionModules.ts)
- [app/src/workbench/sidebar/lazyRows.ts](app/src/workbench/sidebar/lazyRows.ts)
- [app/src/workbench/sidebar/model.ts](app/src/workbench/sidebar/model.ts)
- [app/src/workbench/sidebar/resourceTree.ts](app/src/workbench/sidebar/resourceTree.ts)
- [app/tests/function-modules.test.ts](app/tests/function-modules.test.ts)
- [app/tests/resource-tree.test.ts](app/tests/resource-tree.test.ts)
- [app/tests/scrollbars.test.ts](app/tests/scrollbars.test.ts)
- [app/tests/sidebar-resources.test.tsx](app/tests/sidebar-resources.test.tsx)

</details>



## Overview & Scope

The sidebar and navigation subsystem provides the primary hierarchical control plane for the Eleven workbench. Defined principally in `app/src/workbench/Nav.tsx`, this component manages workspace section folding memory (`useFolderMemory`), view configuration (`useFnView`), target source detection (`useHasSources`), and high-performance virtual list rendering (`NavList`). 

For a deep dive into source file reconstruction, evidence pipelines, and placements, see [Source File Reconstruction (arrange)](#3.2.1).

Sources: `app/src/workbench/Nav.tsx:1-125`

---

## 1. Workbench Navigation Shell & State Hooks

The navigation component coordinates several specialized hooks to initialize and persist the user's workspace layout:
- `useFnView`: Determines default sorting modes (`modules` vs `files`) based on whether functions belong to registered modules (`hasFunctionModules`) [app/src/workbench/Nav.tsx:30-38]().
- `useHasSources`: Determines if the binary contains source paths or Swift metadata (`mayHaveSwift`), driving initial section layout [app/src/workbench/Nav.tsx:50-56]().
- `useFolderMemory`: Loads, saves, and updates folded/expanded section state per project ID (`loadFolds`, `saveFolds`) [app/src/workbench/Nav.tsx:62-92]().

```mermaid
graph TD
  A["Nav.tsx: Nav"] --> B["useFnView()"]
  A --> C["useHasSources()"]
  A --> D["useFolderMemory()"]
  A --> E["NavList()"]
  B --> F["functionModules.ts: hasFunctionModules()"]
  C --> G["binaryInfo.ts: binaryInfoOf()"]
  D --> H["memory.ts: loadFolds() / saveFolds()"]
  E --> I["useListWindow()"]

  subgraph "Code Space"
    B
    C
    D
    E
    F
    G
    H
    I
  end
```
*Figure 1: Navigation Shell Control and Hook Flow.*

Sources: `app/src/workbench/Nav.tsx:30-92`

---

## 2. Functions, Sorting & Modules

The `Functions` subsystem groups and displays binary procedures. It supports filtering and sorting options (`FnSort`: `files`, `modules`, `address`, `name`) and show states (`FnShow`: `all`, `yours`, `renamed`, `imports`) [app/src/workbench/sidebar/model.ts:1-65]().

For binaries built with Unity or similar multi-module architectures, `indexFunctionModules` parses compiler markers (`_RegisterModule_<Name>`, compilation units) to assign functions to logical modules [app/src/workbench/sidebar/functionModules.ts:10-91](). The `FunctionsHead` component renders the filter input and provides a menu for adjusting view parameters [app/src/workbench/sidebar/Functions.tsx:34-88]().

```mermaid
graph TD
  A["Functions.tsx: FunctionsHead"] --> B["model.ts: functionRows()"]
  B --> C["functionModules.ts: indexFunctionModules()"]
  B --> D["model.ts: originOf()"]
  
  subgraph "Code Space"
    A
    B
    C
    D
  end
```
*Figure 2: Function Indexing and Row Generation.*

Sources: `app/src/workbench/sidebar/Functions.tsx:34-88`, `app/src/workbench/sidebar/model.ts:1-65`, `app/src/workbench/sidebar/functionModules.ts:10-91`

---

## 3. Resources Tree & Lazy Rows

The `Resources` component renders application assets, plists, and native files (`app/src/workbench/sidebar/Resources.tsx`) [app/src/workbench/sidebar/Resources.tsx:17-42](). To handle large inventories efficiently:
- `indexResources`: Normalizes paths and constructs a hierarchical directory tree (`resourceTree.ts`) [app/src/workbench/sidebar/resourceTree.ts:48-55]().
- `lazyRows`: Memoizes child row construction on first evaluation to avoid redundant tree traversals (`lazyRows.ts`) [app/src/workbench/sidebar/lazyRows.ts:1-8]().
- `visibleResources`: Computes active flat rows based on folder expansion states [app/src/workbench/sidebar/resourceTree.ts:58-69]().

```mermaid
graph TD
  A["Resources.tsx: Resources"] --> B["resourceTree.ts: indexResources()"]
  B --> C["lazyRows.ts: lazyRows()"]
  B --> D["resourceTree.ts: visibleResources()"]

  subgraph "Code Space"
    A
    B
    C
    D
  end
```
*Figure 3: Resource Tree Indexing and Lazy Evaluation.*

Sources: `app/src/workbench/sidebar/Resources.tsx:17-42`, `app/src/workbench/sidebar/resourceTree.ts:48-69`, `app/src/workbench/sidebar/lazyRows.ts:1-9`

---

## 4. Virtual Lists & Scrollbar Rules

The `NavList` component manages dynamic rendering by computing fixed items, virtual function rows, and empty/search match states, handing the final count to `useListWindow` [app/src/workbench/Nav.tsx:95-125]().

UI layout tests enforce strict styling constraints on sidebars: sidebar components and tab strips are explicitly exempt from drawing scrollbar thumbs, aligning with native desktop conventions (`app/tests/scrollbars.test.ts`) [app/tests/scrollbars.test.ts:7-25]().

```mermaid
graph TD
  A["Nav.tsx: NavList"] --> B["Nav.tsx: useListWindow()"]
  C["scrollbars.test.ts"] --> D["NO_THUMB Set Validation"]

  subgraph "Code Space"
    A
    B
    C
    D
  end
```
*Figure 4: Virtual List Windowing and Scrollbar Constraints.*

Sources: `app/src/workbench/Nav.tsx:95-125`, `app/tests/scrollbars.test.ts:7-25`

---

## 5. Source File Reconstruction

For detailed documentation on how Eleven reconstructs source file hierarchies, uses evidence-backed LLM pipelines, manages placements, and handles mix bars and caching, see [Source File Reconstruction (arrange)](#3.2.1).

Sources: `app/src/workbench/Nav.tsx:1-125`

---

# Page: Source File Reconstruction (arrange)

# Source File Reconstruction (arrange)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/workbench/arrange.ts](app/src/workbench/arrange.ts)
- [app/src/workbench/sidebar/SourceFiles.tsx](app/src/workbench/sidebar/SourceFiles.tsx)
- [app/src/workbench/sidebar/SourceRows.tsx](app/src/workbench/sidebar/SourceRows.tsx)
- [app/src/workbench/sidebar/parts.tsx](app/src/workbench/sidebar/parts.tsx)
- [app/src/workbench/sources.ts](app/src/workbench/sources.ts)
- [app/tests/arrange.live.test.tsx](app/tests/arrange.live.test.tsx)
- [app/tests/arrange.test.ts](app/tests/arrange.test.ts)

</details>



The Source File Reconstruction subsystem (colloquially termed `arrange`) is responsible for bridging low-level binary artifacts (such as functions, string literals, and compiler metadata) back to a hierarchical, human-readable source code representation. Because compiled binaries lose original directory layouts, Eleven combines static heuristic tracing with large language model (LLM) intelligence to reconstruct project trees, associate functions with their original source files, and track the logical reasoning behind each placement.

---

## 1. Static Source Tracing (`sources.ts`)

The tracing pipeline begins by parsing binary strings and Swift/Objective-C type metadata to extract known source file references. In `app/src/workbench/sources.ts`, files are filtered to isolate application code from standard library inclusions.

- **`sourceFiles`**: Scans table rows and type signatures to separate project files from runtime library paths (e.g., standard concurrency or string processing runtimes matched by `LIBRARY` regex) [app/src/workbench/sources.ts:5-34]().
- **`traceStatic`**: Performs zero-engine heuristics, mapping type metadata, accessors, and mangled or plain function names matching a file's stem [app/src/workbench/sources.ts:121-136]().
- **`traceFile`**: Asynchronously extends static traces by scanning binary code references (`codeUsing`) that reference string literal paths left behind by compiler assertions and logs [app/src/workbench/sources.ts:139-155]().

```mermaid
graph TD
  A["ProgramStringsAndTypes"] --> B["sourceFiles"]
  B --> C["FilterLibraryPaths"]
  C --> D["traceStatic"]
  D --> E["MatchAccessorsAndMethods"]
  E --> F["traceFile"]
  F --> G["StaticFileTraceResult"]

  sub-space["Code Entity Space"]
  D -.-> F
  F -.-> H["codeUsing"]
```

**Sources:** `app/src/workbench/sources.ts:1-155]()`

---

## 2. Evidence + LLM Pipeline (`arrange.ts`)

When a user initiates arrangement, Eleven executes a hybrid pipeline in `app/src/workbench/arrange.ts`. Deterministic evidence (embedded paths and structural neighbours) is gathered first. Unplaced functions are then sent to the active ACP agent to deduce remaining logical file groupings.

- **`arrangeFromEvidence`**: Groups functions whose paths are explicitly embedded in the binary (`exact`) or whose code sits adjacently between functions belonging to a known file (`neighbour`) [app/src/workbench/arrange.ts:132-147]().
- **Agent Prompting & Fallbacks**: If unplaced functions remain, Eleven batches and prompts the selected LLM agent, parsing structured JSON responses containing folder rationales and function groupings [app/tests/arrange.test.ts:37-42]().
- **Error Handling**: Failure analyzers (`failureReason` and `failureText`) inspect agent error outputs to detect sign-in walls (`signin`), quota limits (`limit`), network timeouts (`offline`), or unexpected exits (`stopped`) [app/src/workbench/arrange.ts:51-75]().

```mermaid
graph TD
  A["BinaryFunctionsAndTypes"] --> B["arrangeFromEvidence"]
  B --> C["ExactAndNeighbourPlacements"]
  C --> D{"UnplacedFunctionsLeft?"}
  D -- "Yes" --> E["ConstructAgentPrompt"]
  E --> F["AgentLLMExecution"]
  F --> G["ParseAgentJSONResponse"]
  G --> H["CombinedArrangement"]
  D -- "No" --> H

  sub-space["Code Entity Space"]
  B -.-> I["arrangeFromEvidence"]
  E -.-> J["arrangePrompt"]
```

**Sources:** `app/src/workbench/arrange.ts:1-408](), app/tests/arrange.test.ts:1-62]()`

---

## 3. Placements, Reasons & "Why" Metadata

Every reconstructed file in an arrangement carries a `Placement` tier and a structured audit trail of `Why` objects [app/src/workbench/arrange.ts:13-37]().

### Placements
- **`exact`**: The file's path was directly recovered from string literals or symbol tables in the binary.
- **`neighbour`**: The file was inferred because its functions sit contiguously between functions belonging to an `exact` file.
- **`guess`**: The file and its function groupings were hypothesized by an LLM agent.

### Why Metadata Structure
The `Why` discriminated union retains machine-readable proof that can be localized at render time:
- `{ kind: "path", path }`: Direct string match in binary [app/src/workbench/arrange.ts:30]()
- `{ kind: "type", type }`: Type metadata association [app/src/workbench/arrange.ts:31]()
- `{ kind: "neighbours", count }`: Structural code proximity [app/src/workbench/arrange.ts:32]()
- `{ kind: "beside", file }`: Colocation with another file [app/src/workbench/arrange.ts:33]()
- `{ kind: "grouped" }`: Agent grouping [app/src/workbench/arrange.ts:34]()
- `{ kind: "folder", folder, said }`: Hierarchical directory assignment [app/src/workbench/arrange.ts:35]()
- `{ kind: "said", text }`: Raw agent rationale string [app/src/workbench/arrange.ts:36]()

```mermaid
graph TD
  A["ArrangedFile"] --> B["PlacementTier"]
  A --> C["WhyAuditTrail"]
  B --> D["exact"]
  B --> E["neighbour"]
  B --> F["guess"]
  C --> G["pathMatch"]
  C --> H["typeMetadata"]
  C --> I["neighbourProximity"]
  C --> J["agentRationale"]

  sub-space["Code Entity Space"]
  A -.-> K["ArrangedFile"]
  C -.-> L["Why"]
```

**Sources:** `app/src/workbench/arrange.ts:13-103]()`

---

## 4. UI Integration, Progress, and State Handling (`SourceFiles.tsx`)

The sidebar component (`app/src/workbench/sidebar/SourceFiles.tsx`) renders the source tree, triggers arrangement jobs, and manages asynchronous lifecycle states [app/src/workbench/sidebar/SourceFiles.tsx:32-37]().

- **State Machine**:
  - `plain`: Default view before arrangement is computed.
  - `running`: Displays live progress steps (`ArrangeStep[]`) and intermediate evidence [app/src/workbench/sidebar/SourceFiles.tsx:34]().
  - `arranged`: Successfully rendered project file tree.
  - `partial`: Completed with errors or incomplete agent passes, displaying recovery prompts and sign-in actions [app/src/workbench/sidebar/SourceFiles.tsx:36]().
  - `failed`: Terminal failure state with extracted error messages [app/src/workbench/sidebar/SourceFiles.tsx:37]().
- **Interactive Controls**: Includes `ArrangeButton` for triggering runs and contextual menus (`otherAgents`) for switching backing LLM agents mid-flow [app/src/workbench/sidebar/SourceFiles.tsx:130-146]().

```mermaid
graph TD
  A["SourceFilesSidebar"] --> B["useArrangementHook"]
  B --> C{"StateKind"}
  C -- "plain" --> D["RenderArrangeButton"]
  C -- "running" --> E["RenderProgressSteps"]
  C -- "arranged" --> F["RenderFileTree"]
  C -- "partial" --> G["RenderPartialWarningAndSignIn"]
  C -- "failed" --> H["RenderErrorMessage"]

  sub-space["Code Entity Space"]
  B -.-> I["useArrangement"]
  D -.-> J["ArrangeButton"]
  E -.-> K["Running"]
```

**Sources:** `app/src/workbench/sidebar/SourceFiles.tsx:1-448]()`

---

## 5. Caching & Persistence

Arrangements are cached per project identifier (`program.id`) to avoid redundant LLM invocations across application restarts.
- Saved arrangements are retrieved via `savedArrangement(program.id)` on component mount [app/src/workbench/sidebar/SourceFiles.tsx:75-78]().
- Users can clear cached arrangements using `forgetArrangement(program.id)`, resetting the sidebar to its `plain` state [app/src/workbench/arrange.ts:1-12](), [app/src/workbench/sidebar/SourceFiles.tsx:113-117]().

```mermaid
graph TD
  A["WorkbenchLoad"] --> B["savedArrangement"]
  B --> C{"CacheExists?"}
  C -- "Yes" --> D["LoadArrangedState"]
  C -- "No" --> E["DefaultPlainState"]
  D --> F["RenderTree"]
  E --> F
  F --> G["UserActionForget"]
  G --> H["forgetArrangement"]
  H --> E

  sub-space["Code Entity Space"]
  B -.-> I["savedArrangement"]
  H -.-> J["forgetArrangement"]
```

**Sources:** `app/src/workbench/arrange.ts:1-12](), app/src/workbench/sidebar/SourceFiles.tsx:69-126]()`

---

# Page: Code Views & Rendering

# Code Views & Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/script/build-gpuix](app/script/build-gpuix)
- [app/src/debug/useDebug.ts](app/src/debug/useDebug.ts)
- [app/src/workbench/CodeLines.tsx](app/src/workbench/CodeLines.tsx)
- [app/src/workbench/DebugView.tsx](app/src/workbench/DebugView.tsx)
- [app/src/workbench/Find.tsx](app/src/workbench/Find.tsx)
- [app/src/workbench/FindPanel.tsx](app/src/workbench/FindPanel.tsx)
- [app/src/workbench/Listing.tsx](app/src/workbench/Listing.tsx)
- [app/src/workbench/RecoveredView.tsx](app/src/workbench/RecoveredView.tsx)
- [app/src/workbench/RewriteView.tsx](app/src/workbench/RewriteView.tsx)
- [app/src/workbench/SourceView.tsx](app/src/workbench/SourceView.tsx)
- [app/src/workbench/lineCells.ts](app/src/workbench/lineCells.ts)
- [app/src/workbench/state.ts](app/src/workbench/state.ts)
- [app/tests/harness.tsx](app/tests/harness.tsx)
- [app/tests/line-cells.test.ts](app/tests/line-cells.test.ts)
- [app/tests/m8-types-ui.test.tsx](app/tests/m8-types-ui.test.tsx)
- [app/tests/workbench-menus.test.tsx](app/tests/workbench-menus.test.tsx)

</details>



## Purpose and Scope
This page details the implementation of Eleven's code presentation layer. This subsystem translates raw disassembly, decompiled pseudocode, source files, and LLM-assisted code rewrites into interactive GPUIX elements. It covers cell model tokenization (`lineCells.ts`), line listing and gutter management (`CodeLines.tsx`), source and rewrite viewers (`SourceView.tsx`, `RewriteView.tsx`), and the integrated find subsystem.

Sources: `[app/src/workbench/CodeLines.tsx:1-30]`, `[app/src/workbench/lineCells.ts:1-30]`, `[app/src/workbench/SourceView.tsx:1-30]`, `[app/src/workbench/RewriteView.tsx:1-30]()`

---

## 1. Cell Model & Tokenization
Eleven models individual code lines as sequences of styled chunks using `Cell` and `Span` primitives defined in `[app/src/workbench/lineCells.ts:4-10]()`. 

To optimize GPUI rendering performance, `chunksOf` splits an array of cells into contiguous text runs for ASCII content or discrete element blocks ("own" chunks) for syntax items that carry tooltips, click actions, or special rendering requirements like function calls, jumps, tabs, or non-ASCII characters (`[app/src/workbench/lineCells.ts:54-68]()`). 

`spansOf` computes UTF-16 character offsets and color styles across the line cells, merging adjacent cells sharing a color token to minimize the DOM/GPUI node count (`[app/src/workbench/lineCells.ts:24-36]()`).

```mermaid
graph TD
    A["RawLineString"] --> B["tokenize"]
    B --> C["CellArray"]
    C --> D["chunksOf"]
    D --> E["TextChunk (Fixed-Width ASCII)"]
    D --> F["OwnChunk (Links, Calls, Non-ASCII)"]
    C --> G["spansOf"]
    G --> H["SpanArray (UTF-16 Offsets & Colors)"]
    E --> I["GPUI Text Node"]
    F --> I
```
Sources: `[app/src/workbench/lineCells.ts:4-68]`, `[app/src/workbench/lineCells.ts:24-36]()`

---

## 2. Core Listing & CodeLines
`CodeLines` manages individual line rows inside binary analysis views (such as assembly listing and pseudocode views) (`[app/src/workbench/CodeLines.tsx:71-126]()`). 

Key subcomponents and hooks include:
- **`useFind`**: Evaluates active find queries against lines via `lineMatcher`, maintaining an active match index and dispatching scroll commands to `renderer?.scrollToItem` (`[app/src/workbench/CodeLines.tsx:71-87]()`).
- **`JumpMargin`**: Renders control flow jump arrows using an SVG canvas (`arrowSvg`), segregating "quiet" and "active" jump pieces (`[app/src/workbench/CodeLines.tsx:94-106]()`).
- **`Breakpoint`**: Renders interactive breakpoint indicators in the margin, binding clicks to `wb.toggleBreakpoint` (`[app/src/workbench/CodeLines.tsx:116-126]()`).
- **`useCopyLines`**: Handles command shortcuts (`selectAll` and `copy`) to extract line ranges as plain text (`[app/src/workbench/CodeLines.tsx:54-62]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        Q["User Find Query / Selection"]
    end
    subgraph CodeEntitySpace
        Q --> W["lineMatcher"]
        W --> E["useFind"]
        E --> R["CodeLines.tsx"]
        R --> T["JumpMargin"]
        R --> Y["Breakpoint"]
        R --> U["useCopyLines"]
    end
```
Sources: `[app/src/workbench/CodeLines.tsx:54-126]`, `[app/src/workbench/state.ts:35-83]()`

---

## 3. Source, Rewrite, and Recovered Views
Source-level file inspection is mediated through `SourceView`, `RewriteView`, and `RecoveredView` (`[app/src/workbench/SourceView.tsx:60-64]()`, `[app/src/workbench/RewriteView.tsx:1-118]()`).

- **`SourceLines`**: Renders large decompiled source files using `useListWindow` virtualization to maintain high performance with multi-thousand-line source code (`[app/src/workbench/SourceView.tsx:42-57]()`).
- **`useRewrite`**: Manages asynchronous agentic code translation workflows. It queries saved rewrites using `keyFor`, prepares binary/caller context via `requestFor`, and streams line updates during live LLM rewriting (`[app/src/workbench/RewriteView.tsx:72-102]()`).
- **`useTypewriter`**: Gradually reveals rewritten code streams to simulate typing speed or catch up with lagging generation tokens (`[app/src/workbench/RewriteView.tsx:109-117]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["User File Request"]
    end
    subgraph CodeEntitySpace
        A --> B["SourceView.tsx"]
        B --> C["DecompiledFile"]
        B --> D["RecoveredView.tsx"]
        C --> E["SourceLines"]
        E --> F["virtual-list"]
        G["RewriteView.tsx"] --> H["useRewrite"]
        H --> I["useTypewriter"]
        I --> J["WrittenLine"]
    end
```
Sources: `[app/src/workbench/SourceView.tsx:42-84]`, `[app/src/workbench/RewriteView.tsx:72-117]()`

---

## 4. Finding & Search Subsystem
The find subsystem (`Find.tsx`, `FindPanel.tsx`, and hook elements inside `CodeLines.tsx`) provides cross-view text, regex, hex, and numeric matching. 

`useFind` memoizes active matches over the text array (`[app/src/workbench/CodeLines.tsx:71-87]()`). When queries update, state flags like `finding`, `findQuery`, and `findMode` (defined in `[app/src/workbench/state.ts:78-83]()`) coordinate filter criteria across open panels.

Sources: `[app/src/workbench/CodeLines.tsx:71-87]`, `[app/src/workbench/state.ts:78-83]()`

---

# Page: Graphs, Walks & Kernel Bar

# Graphs, Walks & Kernel Bar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/engine/walk.ts](app/src/engine/walk.ts)
- [app/src/workbench/Graph.tsx](app/src/workbench/Graph.tsx)
- [app/src/workbench/KernelBar.tsx](app/src/workbench/KernelBar.tsx)
- [app/src/workbench/WalkBar.tsx](app/src/workbench/WalkBar.tsx)
- [app/src/workbench/ask/place.ts](app/src/workbench/ask/place.ts)
- [app/src/workbench/ask/questions.ts](app/src/workbench/ask/questions.ts)
- [app/src/workbench/ask/threads.ts](app/src/workbench/ask/threads.ts)
- [app/src/workbench/cfg.ts](app/src/workbench/cfg.ts)
- [app/tests/ask-inline.test.tsx](app/tests/ask-inline.test.tsx)
- [app/tests/graph-walk-ui.test.tsx](app/tests/graph-walk-ui.test.tsx)
- [app/tests/graph-walk.test.ts](app/tests/graph-walk.test.ts)

</details>



This leaf page details the architectural implementation and data flow of Eleven's graphical analysis surfaces: Control Flow Graph (CFG) construction and rendering (`Graph.tsx`, `cfg.ts`), the path simulation walk engine and `WalkBar`, the GPU shader inspection `KernelBar`, and code-anchored inline Q&A threads (`threads.ts`, `place.ts`).

---

## 1. Control Flow Graph (CFG) Construction & Rendering

The control flow graph subsystem translates basic block models and disassembly into a visual node-edge layout rendered via GPUI (`@gpuix/react`).

### CFG Layout and Edge Generation
Basic blocks are laid out across rows based on depth from the function entry point [app/src/workbench/cfg.ts:42-68]. 
* **`linesIn`**: Filters assembly lines that fall within a block's address range (`start` to `end`) [app/src/workbench/cfg.ts:31-40].
* **`layers`**: Computes topological depth tiers for each block using its successors [app/src/workbench/cfg.ts:42-51].
* **`layoutGraph`**: Measures row dimensions, centers the widest row, assigns coordinates (`x`, `y`, `height`), and computes typed graph edges (`edgeKind`: `taken`, `fallthrough`, `always`, `back`) [app/src/workbench/cfg.ts:60-88].
* **`edgeImages`**: Because painting a single massive SVG for a complex graph exceeds GPUI performance limits, Eleven splits edges into lightweight individual SVG elements [app/src/workbench/cfg.ts:115-127].

```mermaid
graph TD
    A["layoutGraph"] --> B["layers"]
    A --> C["linesIn"]
    B --> D["Block Placed Node"]
    C --> D
    D --> E["edgeKind"]
    E --> F["edgeImages"]
    F --> G["Graph.tsx Render Engine"]

    subgraph Code Entity Space
        A:::code
        B:::code
        C:::code
        D:::code
        E:::code
        F:::code
        G:::code
    end

    classDef code font-family:monospace;
```
Sources: [app/src/workbench/cfg.ts:31-127](), [app/src/workbench/Graph.tsx:1-106]()

### GPUI Graph Rendering (`Graph.tsx`)
`Graph.tsx` manages viewport transformations (`Camera`, panning, zooming, and pinch gestures) and draws individual block containers (`BlockBox`) and instruction line items (`Instruction`) [app/src/workbench/Graph.tsx:39-101]. Selected blocks, group folding, and walk step highlights update dynamically based on the workbench state (`Bench`).

```mermaid
graph TD
    H["GraphView"] --> I["BlockBox"]
    I --> J["Instruction"]
    I --> K["StepBadge"]
    H --> L["Edges"]

    subgraph Code Entity Space
        H:::code
        I:::code
        J:::code
        K:::code
        L:::code
    end

    classDef code font-family:monospace;
```
Sources: [app/src/workbench/Graph.tsx:39-106]()

---

## 2. The Walk Engine & `WalkBar`

The walk engine allows an agent to simulate execution step-by-step through a function's CFG based on user-supplied inputs, displaying the path dynamically on the graph.

### Walk Engine and Caching (`walk.ts`)
* **`signatureParams` & `inputTemplate`**: Parses function signatures (e.g., `void entry(int param_1)`) to build an input parameter template [app/src/engine/walk.ts:31-45].
* **`walkPrompt`**: Compiles a strict prompt containing the target function, pseudocode, formatted block successors, and input variables, commanding the model to output a step-by-step JSON simulation without running tools [app/src/engine/walk.ts:53-72].
* **`walkPath`**: Manages execution state, checks local disk caches under `cacheRoot()`, requests asynchronous LLM evaluation (`askWarm`), and parses the resulting walk sequence (`parseWalk`) [app/src/engine/walk.ts:138-150].

### Walk Bar UI (`WalkBar.tsx`)
`useWalk(fn)` manages the interactive walker state (`WalkRun`), handles play/pause timers for stepping through path animations (`PLAY_MS`), and converts steps into visual graph overlay marks (`walkMarks`) [app/src/workbench/WalkBar.tsx:46-116, 128-138].

Sources: [app/src/engine/walk.ts:1-155](), [app/src/workbench/WalkBar.tsx:1-138]()

---

## 3. The Kernel Bar (`KernelBar.tsx`)

The `KernelBar` component provides dedicated inspection and AI-driven translation tools for GPU compute shaders and kernels (CUDA PTX, Metal AIR, HIP metadata) [app/src/workbench/KernelBar.tsx:1-44].

* **`shaderPlace`**: Generates a code reference (`AskPlace`) pointing to the native intermediate representation (PTX, AIR, or code object metadata) of a selected shader function [app/src/workbench/KernelBar.tsx:41-44].
* **`useKernelRewrite`**: Asynchronous hook that coordinates live kernel translation. It reads cached rewrites via `savedKernelRewrite` or streams generation updates using `rewriteKernel` into a state machine (`Phase`: `reading`, `writing`, `done`, `failed`) [app/src/workbench/KernelBar.tsx:67-91].
* **`useKernelNotes`**: Triggers architectural code explanations for compute kernels asynchronously [app/src/workbench/KernelBar.tsx:93-114].

Sources: [app/src/workbench/KernelBar.tsx:1-114]()

---

## 4. Inline Ask Threads & Contextual Q&A

Inline ask threads enable localized, contextual conversations anchored to specific code ranges or lines across listings, pseudocode, and text views [app/src/workbench/ask/threads.ts:1-24].

### Thread Data Flow & State Management (`threads.ts`)
* **`Turn`**: Represents a single question-answer exchange, tracking status (`asking`, `done`, `failed`), streaming reply snippets, and automatic refactoring suggestions (`rename`) [app/src/workbench/ask/threads.ts:11-19].
* **`askInThread`**: Sends a prompt incorporating prior context (`earlier`) to the engine (`askAbout`), streams incremental token updates via `writeTurn`, and automatically proposes symbol renames if the agent's response dictates a rename pattern [app/src/workbench/ask/threads.ts:92-116].
* **`requestFor` & `warmFor`**: Configures quick-ask agent parameters and pre-warms background LLM connections before the user finishes typing selections [app/src/workbench/ask/threads.ts:73-89].

### Place & Question Heuristics (`place.ts`, `questions.ts`)
* **`AskPlace` / `askRange`**: Resolves the exact active view, line range (`from`, `to`), and syntax fence (`c`, `asm`, `ptx`) for any focused editor region [app/src/workbench/ask/place.ts:7-50].
* **`suggestedQuestions`**: Analyzes text patterns using regex heuristics (`UNNAMED`, `ODD_NUMBER`, `BRANCH`) to surface context-aware prompt suggestions (e.g., explaining magic numbers, naming unlabelled symbols, or converting assembly to C) [app/src/workbench/ask/questions.ts:5-27].

Sources: [app/src/workbench/ask/threads.ts:1-116](), [app/src/workbench/ask/place.ts:1-66](), [app/src/workbench/ask/questions.ts:1-27]()

---

# Page: Edits, Patches, Annotations & Suggestions

# Edits, Patches, Annotations & Suggestions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/engine/edits.ts](app/src/engine/edits.ts)
- [app/src/engine/project.ts](app/src/engine/project.ts)
- [app/src/workbench/Annotate.tsx](app/src/workbench/Annotate.tsx)
- [app/src/workbench/Suggestions.tsx](app/src/workbench/Suggestions.tsx)
- [app/src/workbench/Tools.tsx](app/src/workbench/Tools.tsx)
- [app/tests/edits.test.ts](app/tests/edits.test.ts)
- [app/tests/m8-patch.test.ts](app/tests/m8-patch.test.ts)

</details>



## Purpose and Scope
This section covers the mutation, state persistence, annotation, and review subsystems of Eleven. It details how user actions and agent interventions are tracked as atomic edits in `edits.ts`, serialized via `project.ts`, compiled into binary file modifications via `patch.ts`, presented through user interfaces in `Annotate.tsx` and `Suggestions.tsx`, and organized inside dockable window components in `Tools.tsx`.

Sources: `app/src/engine/edits.ts`, `app/src/engine/project.ts`, `app/src/workbench/Suggestions.tsx`, `app/src/workbench/Annotate.tsx`, `app/src/workbench/Tools.tsx`

---

## 1. The Transaction Log and Edit Subsystem (`edits.ts`)

Eleven tracks all project alterations via a centralized edit log. Every metadata change—such as renaming symbols, adding notes, writing comments, setting colors, placing bookmarks, patching bytes, or modifying breakpoints—is expressed as a `Change` and recorded through `record()` [app/src/engine/edits.ts:9-35, app/src/engine/edits.ts:156-169].

### Core Data Structures
- **`Author`**: Union type distinguishing between user actions (`{ kind: "you" }`) and autonomous or assisted agent modifications (`{ kind: "agent"; agent: string; chat: string | null }`) [app/src/engine/edits.ts:13].
- **`Edit`**: Represents a single tracked alteration containing an immutable `id`, timestamps (`at`, `changedAt`), the `Author`, the target `field` (`EditField`), a unique item `key`, `before` and `after` string representations, an `EditStatus` (`"applied"`, `"proposed"`, `"rejected"`, `"undone"`), and an optional `reason` for agent suggestions [app/src/engine/edits.ts:20-32].
- **`Change`**: A lightweight structural tuple containing `field`, `key`, `before`, and `after` values [app/src/engine/edits.ts:34].

### Folding and Monotonic Timestamping
To prevent rapid successive inputs (such as typing notes character by character) from bloating the transaction log, `record()` implements a folding window (`MERGE_MS = 60_000`) [app/src/engine/edits.ts:37, app/src/engine/edits.ts:151-169]. If the incoming change shares the same field, key, and author as the latest applied edit within one minute, it folds into that entry [app/src/engine/edits.ts:151-153].

Timestamps are generated via a strictly monotonic clock (`stamp()`) that ensures entry ordering never ties, even when multiple writes occur within the same millisecond [app/src/engine/edits.ts:42-45].

```mermaid
graph TD
    "UserAction" --> [record]
    subgraph "edits.ts"
        [record] -->|"Check Last Edit"| [folds]
        [folds] -->|"Within 60s & Same Author"| [MergeEdit]
        [folds] -->|"New Key or Expired Window"| [AppendNewEdit]
        [AppendNewEdit] --> [trim]
        [MergeEdit] --> [trim]
    end
    [trim] --> "ProjectState"

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Transaction logging and folding flow in `edits.ts`.*

Sources: `app/src/engine/edits.ts`, `app/tests/edits.test.ts`

---

## 2. Project Persistence and State Serialization (`project.ts`)

Projects encapsulate all analysis metadata associated with a specific binary target. A project is uniquely identified by the SHA-256 hash of its binary file, computed via `projectId()` [app/src/engine/project.ts:29-37].

### State Schema and In-Memory Caching
The `Project` structure contains multiple maps and arrays managed uniformly via `fieldMap()` and `withField()` helpers in `edits.ts` [app/src/engine/edits.ts:52-103]:
- `names`, `notes`, `comments`, `colors`, `types`, `formats`, `breakpoints`: `ReadonlyMap<string, string>` instances [app/src/engine/project.ts:108-125].
- `bookmarks`, `patches`, `groups`: Structured entity arrays [app/src/engine/project.ts:110-117].
- `edits`: The complete immutable transaction log (`readonly Edit[]`) [app/src/engine/project.ts:125].

Unsaved changes are held in an in-memory map (`unsaved`) and written to disk via `saveProject()` or when the application terminates [app/src/engine/project.ts:149-163]. Schemas are validated at the boundaries using Zod (`PROJECT`) [app/src/engine/project.ts:134-146].

Sources: `app/src/engine/project.ts`, `app/src/engine/edits.ts`

---

## 3. Byte Patches and Working Copies (`patch.ts`)

Binary patching allows users to alter executable machine code without modifying the immutable source binary on disk. 

### Patch Execution Lifecycle
1. **Validation**: Byte strings are parsed and checked for valid hexadecimal representation. Invalid hex throws descriptive plain-word errors (tested in `m8-patch.test.ts`) [app/tests/m8-patch.test.ts:72].
2. **Recording**: Applying patches updates the project’s `patches` list via `patchBytes()` [app/tests/m8-patch.test.ts:45].
3. **Isolation**: Patches are written to an export copy or virtual mapped layer (`ELEVEN_EXPORT_DIR`), ensuring the original target file remains pristine [app/tests/m8-patch.test.ts:32-56].
4. **Re-patching**: Writing a patch to an address that already has a patch replaces the existing entry rather than duplicating it [app/tests/m8-patch.test.ts:65-68].

```mermaid
graph TD
    "UserPatchRequest" --> [patchBytes]
    subgraph "patch.ts & m8-patch.test.ts"
        [patchBytes] -->|"Validate Hex"| [CheckValid]
        [CheckValid] -->|"Invalid"| [ThrowError]
        [CheckValid] -->|"Valid"| [RecordPatch]
        [RecordPatch] --> [UpdateProjectEdits]
        [UpdateProjectEdits] --> [WriteToExportBuffer]
    end
    [WriteToExportBuffer] --> "PatchedBinaryCopy"

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Byte patch validation and application pipeline.*

Sources: `app/tests/m8-patch.test.ts`, `app/src/engine/project.ts`

---

## 4. Annotations and User Commands (`Annotate.tsx`)

The UI provides inline editing components and global shortcuts for binary analysis markup.

### Key Components
- **`CommentBar`**: Renders an inline text input strip beneath code listings for attaching notes to specific instruction addresses, supporting quick save and undo notifications [app/src/workbench/Annotate.tsx:16-37].
- **`LabelBar`**: Enables labeling of control flow graph block groups for summary display and exports [app/src/workbench/Annotate.tsx:40-59].
- **`UndoToast`**: Displays a floating status notification at the base of the editor with an embedded Undo action that automatically times out after 5 seconds (`TOAST_MS`) unless active editing is occurring [app/src/workbench/Annotate.tsx:62-88].
- **`useSubjectCommands()`**: Registers keyboard shortucts (`rename`, `comment`, `xrefs`, `bookmark`, `patch`, type marking, and radix toggles) against active workspace selections [app/src/workbench/Annotate.tsx:91-112].

Sources: `app/src/workbench/Annotate.tsx`

---

## 5. Suggestions and Agent Review Workflow (`Suggestions.tsx`)

When autonomous agents or connected LLMs propose code modifications (such as suggested renames, notes, or patches), those modifications enter the project edit log in the `"proposed"` status.

### Review Lifecycle
- **`belongsTo()`**: Filters proposed edits to ensure suggestions correspond to the active chat session or unassigned agent context [app/src/workbench/Suggestions.tsx:32-36].
- **`Card`**: Renders individual suggestion units showing the change field, original value, proposed value, agent reasoning, and interactive **Accept** / **Decline** triggers [app/src/workbench/Suggestions.tsx:39-93].
- **Settling and Dismissal**: Decided cards display completion feedback and automatically dismiss after 6 seconds (`SETTLED_FOR_MS`) unless hovered by the user pointer [app/src/workbench/Suggestions.tsx:28-50, app/src/workbench/Suggestions.tsx:82-89]. Accepted changes can be directly undone via an inline undo button [app/src/workbench/Suggestions.tsx:85].

```mermaid
graph TD
    "AgentProposal" --> [propose]
    subgraph "Suggestions.tsx & edits.ts"
        [propose] -->|"Status: Proposed"| [SuggestionsCard]
        [SuggestionsCard] -->|"User Clicks Accept"| [accept]
        [SuggestionsCard] -->|"User Clicks Decline"| [decline]
        [accept] -->|"Status: Applied"| [ProjectState]
        [decline] -->|"Status: Rejected"| [DismissedCard]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Agent suggestion review and state transition workflow.*

Sources: `app/src/workbench/Suggestions.tsx`, `app/src/engine/edits.ts`

---

## 6. Workbench Tools and Docks (`Tools.tsx`)

Tools in Eleven are housed within flexible, dockable panel regions (bottom and right zones) managed by `Tools.tsx` and `dockOrder.ts`.

### Layout and Interactions
- **`ToolBody`**: Routes rendering to the correct tool implementation (`AgentTab`, `Inspector`, `References`, `FindPanel`, `DebugView`, `Terminal`, or `Patches`) [app/src/workbench/Tools.tsx:19-40].
- **`DockTabs`**: Renders navigable tab rows supporting click-to-switch, drag-and-drop tab reordering, and auxiliary context menus [app/src/workbench/Tools.tsx:54-108].
- **`BottomDock`**: Provides resize handles, collapsible headers, and scroll-managed tool containers for details and diagnostic output panes [app/src/workbench/Tools.tsx:112-125].

Sources: `app/src/workbench/Tools.tsx`

---

## 7. System Architecture to Code Entity Mapping

The following diagram bridges high-level architectural concepts to concrete codebase symbols across the edit, patch, and annotation subsystems.

```mermaid
graph TB
    subgraph "Natural Language Space"
        A["Transaction Log"]
        B["Project Persistence"]
        C["Byte Patch Engine"]
        D["Agent Suggestions UI"]
        E["Inline Annotations"]
    end

    subgraph "Code Entity Space"
        F["app/src/engine/edits.ts"]
        G["app/src/engine/project.ts"]
        H["app/tests/m8-patch.test.ts"]
        I["app/src/workbench/Suggestions.tsx"]
        J["app/src/workbench/Annotate.tsx"]
    end

    A -->|"Implements Edit, record(), undoTarget()"| F
    B -->|"Implements Project, loadProject(), saveProject()"| G
    C -->|"Tests patchBytes() and hex validation"| H
    D -->|"Renders Card, belongsTo(), accept()"| I
    E -->|"Renders CommentBar, LabelBar, UndoToast"| J

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4: Mapping natural language analysis concepts to underlying TypeScript modules.*

Sources: `app/src/engine/edits.ts`, `app/src/engine/project.ts`, `app/tests/m8-patch.test.ts`, `app/src/workbench/Suggestions.tsx`, `app/src/workbench/Annotate.tsx`

---

# Page: Debugging (LLDB/DAP)

# Debugging (LLDB/DAP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/icons/debug-continue.svg](app/assets/icons/debug-continue.svg)
- [app/assets/icons/debug-pause.svg](app/assets/icons/debug-pause.svg)
- [app/assets/icons/debug-restart.svg](app/assets/icons/debug-restart.svg)
- [app/assets/icons/debug-step-instruction.svg](app/assets/icons/debug-step-instruction.svg)
- [app/assets/icons/debug-step-into.svg](app/assets/icons/debug-step-into.svg)
- [app/assets/icons/debug-step-out.svg](app/assets/icons/debug-step-out.svg)
- [app/assets/icons/debug-step-over.svg](app/assets/icons/debug-step-over.svg)
- [app/assets/icons/debug-stop.svg](app/assets/icons/debug-stop.svg)
- [app/src/debug/dap.ts](app/src/debug/dap.ts)
- [app/src/debug/useDebug.ts](app/src/debug/useDebug.ts)
- [app/src/workbench/CodeLines.tsx](app/src/workbench/CodeLines.tsx)
- [app/src/workbench/DebugView.tsx](app/src/workbench/DebugView.tsx)
- [app/src/workbench/state.ts](app/src/workbench/state.ts)
- [app/tests/m9-dap.test.ts](app/tests/m9-dap.test.ts)

</details>



## Purpose and Scope

The debugging subsystem in Eleven provides a live, interactive debugging bridge using the Debug Adapter Protocol (DAP), specifically targeting `lldb-dap`. It allows reverse engineers to launch or attach to binaries, inspect call stacks, evaluate expressions, manage threads and registers, and toggle breakpoints directly from the workbench code view gutters and the dedicated `DebugView` panel. 

---

## 1. DAP Protocol Client (`dap.ts`)

The minimal Debug Adapter Protocol client is implemented in `app/src/debug/dap.ts`. The `DapClient` class spawns the underlying adapter process, manages message framing via a byte decoder, correlates requests with responses using incrementing sequence numbers, and dispatches asynchronous events to registered listeners [app/src/debug/dap.ts:27-50]().

- **Framing & Transport**: Spawns the adapter process using `start()` [app/src/debug/dap.ts:40]() and processes incoming chunks through a `Decoder` [app/src/debug/dap.ts:4-5]().
- **Request Correlation**: The `request()` method generates a sequence number (`seq`), constructs a DAP payload, and stores a pending promise resolver/rejecter in a map before writing the framed payload to `stdin` [app/src/debug/dap.ts:83-90]().
- **Breakpoints**: Supports setting source breakpoints (`setBreakpoints`), function breakpoints (`setFunctionBreakpoints`), and precise instruction address breakpoints (`setInstructionBreakpoints`) [app/src/debug/dap.ts:104-115](). Instruction breakpoints leverage LLDB's launch mechanism without address randomization so that static file addresses align with runtime memory addresses.

```mermaid
graph TD
    subgraph "DAP Protocol Layer"
        DapClient[DapClient] -->|spawns| Proc[ChildProcess lldb-dap]
        Proc -->|stdout chunk| Decoder[Decoder buffer]
        Decoder -->|parsed message| Receive[DapClient.receive]
        Receive -->|response success/fail| Pending[Pending Requests Map]
        Receive -->|event body| Listeners[Event Listeners]
    end
    
    Sources: "app/src/debug/dap.ts:32-90"
```

Sources: `app/src/debug/dap.ts:32-90`

---

## 2. Debug Session Management (`useDebug.ts`)

The `useDebug` hook drives an active LLDB debug session, maintaining the current session status, output logs, thread states, and stack frames [app/src/debug/dap.ts:none, app/src/debug/useDebug.ts:119-323]().

### Status Transitions (`DebugStatus`)
The `DebugStatus` union type models the lifecycle of a debug session [app/src/debug/useDebug.ts:16-23]():
- `idle`: No active session.
- `starting`: Adapter and target initialization in progress.
- `running`: Program is executing.
- `stopped`: Paused at a breakpoint, step, or signal, containing reasons, thread IDs, call stack frames (`StackFrame`), loaded variable scopes (`LoadedScope`), and thread lists (`Thread`).
- `exited`: Target process terminated with an optional exit code.
- `error`: Encountered a failure (such as missing `lldb-dap` or macOS hardened runtime restrictions).

### Agent Integration
`describeSession()` serializes the active debug status, recent output lines, and register contents into a text representation optimized for AI agents to reason about runtime execution state [app/src/debug/useDebug.ts:95-116]().

```mermaid
graph TD
    subgraph "State Machine"
        Idle[idle] -->|launch / attach| Starting[starting]
        Starting -->|initialized| Running[running]
        Running -->|breakpoint / pause| Stopped[stopped]
        Stopped -->|continue / step| Running
        Running -->|process exit| Exited[exited]
        Starting -->|error / permission denied| Error[error]
    end

    Sources: "app/src/debug/useDebug.ts:16-23"
```

Sources: `app/src/debug/useDebug.ts:16-23`

---

## 3. Workbench UI & Integration (`DebugView.tsx` & `CodeLines.tsx`)

The workbench integrates debugging capabilities directly into the listing gutters and docks via `DebugView.tsx` and `CodeLines.tsx`.

### `DebugView` Panes
`DebugView` provides a tabbed interface (`Page`) for inspecting runtime data [app/src/debug/DebugView.tsx:17-25]():
1. **Stack**: Displays call frames. Clicking a frame resolves its owning function via address matching and navigates the decompiler view [app/src/debug/DebugView.tsx:37-69]().
2. **Threads**: Lists active execution threads and highlights the currently stopped thread [app/src/debug/DebugView.tsx:113-126]().
3. **Registers**: Renders CPU register values extracted from variable scopes.
4. **Breakpoints**: Manages registered breakpoints.
5. **Output**: Displays program stdout/stderr and evaluation results with color coding (`OutputLine`) [app/src/debug/DebugView.tsx:128-144]().

### Variable Inspection (`VarRow`)
Variables and scopes are lazy-loaded through `VarRow`, which recursively queries child variables via variable references (`reference > 0`) when expanded by the user [app/src/debug/DebugView.tsx:72-93]().

### Gutter Breakpoints (`CodeLines.tsx`)
In binary listings and source views, the `Breakpoint` component renders in the gutter beside each instruction [app/src/workbench/CodeLines.tsx:116-126]():
- Clicking the gutter toggles the breakpoint address in `UiState.breakpoints` via `wb.toggleBreakpoint(addr)` [app/src/workbench/CodeLines.tsx:122]() and syncs with the active DAP session [app/src/debug/useDebug.ts:62-66]().
- When paused, an icon marks the current instruction pointer (`debugPc`) [app/src/workbench/CodeLines.tsx:123]().

```mermaid
graph TD
    subgraph "Workbench UI Integration"
        CodeLines[CodeLines.tsx] -->|toggleBreakpoint| UiState[UiState.breakpoints]
        UiState -->|syncBreakpoints| UseDebug[useDebug.ts]
        UseDebug -->|setInstructionBreakpoints| DapClient[dap.ts]
        DebugView[DebugView.tsx] -->|renders tabs| Stack[Stack Frames]
        DebugView -->|renders variables| VarRow[VarRow Component]
        VarRow -->|load variables reference| DapClient
    end

    Sources: "app/src/workbench/CodeLines.tsx:116-126", "app/src/workbench/DebugView.tsx:72-93", "app/src/debug/useDebug.ts:62-66"
```

Sources: `app/src/workbench/CodeLines.tsx:116-126`, `app/src/workbench/DebugView.tsx:72-93`, `app/src/debug/useDebug.ts:62-66`

---

## 4. Live Debug Bridge & Icons

The debugging subsystem is supported by vector icon assets located in `app/assets/icons/`:
- `debug-continue.svg` [app/assets/icons/debug-continue.svg:1-1]()
- `debug-step-over.svg` [app/assets/icons/debug-step-over.svg:1]()
- `debug-step-into.svg` [app/assets/icons/debug-step-into.svg:1]()
- `debug-step-out.svg` [app/assets/icons/debug-step-out.svg:1]()
- `debug-step-instruction.svg` [app/assets/icons/debug-step-instruction.svg:1]()
- `debug-restart.svg` [app/assets/icons/debug-restart.svg:1]()
- `debug-pause.svg` [app/assets/icons/debug-pause.svg:1]()
- `debug-stop.svg`

These icons bind directly to debugger actions exposed by the `Debug` control interface in `useDebug.ts`, enabling immediate execution control from the workbench status bar and header toolbars [app/src/debug/useDebug.ts:27-52]().

Sources: `app/assets/icons/debug-continue.svg:1-1`, `app/assets/icons/debug-step-over.svg:1-2`, `app/assets/icons/debug-step-into.svg:1-2`, `app/assets/icons/debug-step-out.svg:1-2`, `app/assets/icons/debug-step-instruction.svg:1-2`, `app/assets/icons/debug-restart.svg:1-2`, `app/assets/icons/debug-pause.svg:1-2`, `app/src/debug/useDebug.ts:27-52`

---

# Page: Agents & Chat

# Agents & Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/agents/clis.ts](app/src/agents/clis.ts)
- [app/src/agents/detect.ts](app/src/agents/detect.ts)
- [app/src/agents/goals.ts](app/src/agents/goals.ts)
- [app/src/agents/icons.ts](app/src/agents/icons.ts)
- [app/src/agents/registry.ts](app/src/agents/registry.ts)
- [app/src/agents/session.ts](app/src/agents/session.ts)
- [app/src/bridge/server.ts](app/src/bridge/server.ts)
- [app/src/chat/useThread.ts](app/src/chat/useThread.ts)
- [app/tests/agent-command.test.ts](app/tests/agent-command.test.ts)
- [app/tests/agent-detect.test.ts](app/tests/agent-detect.test.ts)
- [app/tests/goals.test.ts](app/tests/goals.test.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of how Eleven discovers, launches, and converses with Agent Client Protocol (ACP) agents. Eleven acts as an ACP host, coordinating agent sessions, provisioning Model Context Protocol (MCP) servers (such as REA and Eleven's internal tools), managing permissions, rendering chat threads, and bridging natural language commands to internal reverse-engineering functions.

For deep technical details, see the child pages:
- [Agent Registry, Detection & Launch](#4.1)
- [Agent Sessions & Permissions](#4.2)
- [Chat Threads & UI](#4.3)
- [Bridge & MCP Tool Server](#4.4)
- [Skills & Playbooks](#4.5)

---

## 4.1. Agent Registry, Detection & Launch

Eleven discovers available agents by fetching the public ACP agent registry (`https://cdn.agentclientprotocol.com/registry/v1/latest/registry.json`) and merging it with local fallbacks [app/src/agents/registry.ts:7-178](). It scans the host environment using shell detection, login shell adoption (`adoptLoginShell`), and path lookups (`findOnPath`) to locate binaries or global node/python packages [app/src/agents/detect.ts:26-149]().

```mermaid
graph TD
    A["loadAgents() registry.ts"] -->|Fetch/Cache| B["parseRegistry() registry.ts"]
    C["detectInstalled() detect.ts"] -->|Scan PATH & Home| D["standaloneAcp() detect.ts"]
    B --> E["AgentEntry registry.ts"]
    D --> F["NativeCommand detect.ts"]
    E & F --> G["Agent Picker & Launch"]
```
*Sources: `app/src/agents/registry.ts:169-178`, `app/src/agents/detect.ts:26-149`*

For details on agent icons, version parsing, custom command configurations, and fallback pick mechanics, see [Agent Registry, Detection & Launch](#4.1).

---

## 4.2. Agent Sessions & Permissions

Once an agent is selected, Eleven spawns an `AgentSession` process adhering to the ACP specification. Sessions dynamically provision MCP servers via `toolServers()` in `app/src/agents/session.ts`, granting agents access to REA binary analysis tools (`reaServer`), Eleven workbench commands (`elevenServer`), and custom user-defined servers [app/src/agents/session.ts:96-104]().

```mermaid
graph TD
    A["AgentSession session.ts"] -->|Spawn Process| B["ACP Protocol Stream"]
    A -->|Provision MCP| C["reaServer() session.ts"]
    A -->|Provision MCP| D["elevenServer() session.ts"]
    A -->|Control Goals| E["goalControl() goals.ts"]
```
*Sources: `app/src/agents/session.ts:36-138`, `app/src/agents/goals.ts:4-8`*

Specialized tool families are filtered based on target binary types (e.g., Android, Electron, or native binaries) to protect context limits [app/src/agents/session.ts:43-58](). Agent goal controls (such as Codex pause/clear commands) are intercepted directly via `goalControl()` [app/src/agents/goals.ts:4-8](). For details on ACP message handling, permission presets, and prompts, see [Agent Sessions & Permissions](#4.2).

---

## 4.3. Chat Threads & UI

The chat interface manages conversation history, user input compositing, stream buffers, and asynchronous prompt execution via `useThread()` [app/src/chat/useThread.ts:31-48](). When a user submits a prompt, `firstPrompt()` combines the opened target state (`opening()`), strict operating constraints (disallowing external disassemblers like IDA/Hopper), recent transcript history, and user input [app/src/chat/useThread.ts:53-100]().

```mermaid
graph TD
    A["User Input useThread.ts"] -->|firstPrompt()| B["useThread() hook"]
    B -->|Dispatch| C["threadReducer() thread.ts"]
    B -->|Stream Events| D["useStreamBuffer() streamBuffer.ts"]
    D --> E["MessageView / MessageRow UI"]
```
*Sources: `app/src/chat/useThread.ts:31-100`*

For details on the thread state reducer, inline mentions, command palettes, attachments, and UI rendering components, see [Chat Threads & UI](#4.3).

---

## 4.4. Bridge & MCP Tool Server

Eleven establishes a local Unix domain socket or named pipe server via `startBridge()` [app/src/bridge/server.ts:33-58]() to bridge MCP tool executions from the agent back into the running desktop window. The bridge server processes incoming JSON requests, maps them to internal handlers, and returns execution outputs securely.

```mermaid
graph TD
    A["Agent MCP Client"] -->|Local Socket / Pipe| B["startBridge() server.ts"]
    B -->|Parse JSON| C["BridgeHandler server.ts"]
    C -->|Execute & Reply| D["Eleven Window State"]
```
*Sources: `app/src/bridge/server.ts:9-58`*

For details on the bridge protocol, specific `mcp.ts` tool definitions exposed to agents, and `reaProxy` integrations, see [Bridge & MCP Tool Server](#4.4).

---

## 4.5. Skills & Playbooks

Agents can leverage predefined workflows and playbooks stored in `app/skills` (such as decompile, name-functions, and first-look analysis). These playbooks provide structured multi-step instructions for reverse-engineering complex binaries.

```mermaid
graph TD
    A["app/skills SKILL.md"] -->|load.ts| B["shownText() useThread.ts"]
    B --> C["Prompt Context"]
    C --> D["Agent Execution"]
```
*Sources: `app/src/chat/useThread.ts:28`*

For details on loading mechanisms, custom skill formats, and prompt injection guidelines, see [Skills & Playbooks](#4.5).

---

# Page: Agent Registry, Detection & Launch

# Agent Registry, Detection & Launch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/agents/clis.ts](app/src/agents/clis.ts)
- [app/src/agents/describe.ts](app/src/agents/describe.ts)
- [app/src/agents/detect.ts](app/src/agents/detect.ts)
- [app/src/agents/icons.ts](app/src/agents/icons.ts)
- [app/src/agents/picks.ts](app/src/agents/picks.ts)
- [app/src/agents/registry.ts](app/src/agents/registry.ts)
- [app/src/bridge/server.ts](app/src/bridge/server.ts)
- [app/src/chat/Attachments.tsx](app/src/chat/Attachments.tsx)
- [app/src/workbench/TabBar.tsx](app/src/workbench/TabBar.tsx)
- [app/src/workbench/actions.ts](app/src/workbench/actions.ts)
- [app/tests/agent-command.test.ts](app/tests/agent-command.test.ts)
- [app/tests/agent-detect.test.ts](app/tests/agent-detect.test.ts)
- [app/tests/agent-picks.test.ts](app/tests/agent-picks.test.ts)
- [app/tests/describe.test.ts](app/tests/describe.test.ts)
- [app/tests/fixtures/fakeAgent.ts](app/tests/fixtures/fakeAgent.ts)

</details>



## Purpose & Scope
This page documents the agent management subsystem of Eleven, which is responsible for discovering, registering, detecting, and launching Agent Client Protocol (ACP) compliant agents. This includes remote registry fetching, local fallback caching, shell environment adoption, executable verification via binary help probes, user preference (picks) persistence, and translation of raw tool execution inputs into human-readable descriptions.

Sources:
- `app/src/agents/registry.ts:1-179`
- `app/src/agents/detect.ts:1-164`
- `app/src/agents/describe.ts:1-88`

---

## 1. Agent Registry & Distribution Schema
Eleven synchronizes its known agent capabilities with a public CDN-hosted registry index while preserving offline functionality through local caching [app/src/agents/registry.ts:7-10, app/src/agents/registry.ts:168-178]. 

### Types & Data Structures
The registry models agents using `AgentEntry` types, supporting multiple distribution backends (`npx`, `uvx`, `binary`, and direct shell `command`) [app/src/agents/registry.ts:24-37].

```typescript
export type Distribution =
  | { readonly kind: "npx"; readonly run: PackageRun }
  | { readonly kind: "uvx"; readonly run: PackageRun }
  | { readonly kind: "binary"; readonly build: BinaryBuild }
  | { readonly kind: "command"; readonly command: string; readonly args: readonly string[] };

export type AgentEntry = {
  readonly id: string;
  readonly name: string;
  readonly description: string;
  readonly version: string;
  readonly iconUrl: string | null;
  readonly distribution: Distribution;
};
```

### Registry Synchronization & Parsing
The function `loadAgents()` checks if the cached registry file at `cacheRoot()/agents/registry.json` is fresher than `MAX_AGE_MS` (24 hours) [app/src/agents/registry.ts:5-10, app/src/agents/registry.ts:169-178]. If stale or missing, it downloads the remote index; upon failure, it gracefully falls back to the cache [app/src/agents/registry.ts:151-178].

Featured agents (such as `claude-acp`, `codex-acp`, and `grok-build`) are prioritized during sorting, followed by alphabetically ordered entries combined with local overrides like `aster` [app/src/agents/registry.ts:55-69, app/src/agents/registry.ts:134-141]. Custom agents typed in settings are parsed into an `AgentEntry` via `customAgentEntry()` using `commandWords()` to handle quoted executable paths with spaces [app/src/agents/registry.ts:41-52].

Sources:
- `app/src/agents/registry.ts:1-179`
- `app/tests/agent-command.test.ts:1-30`

---

## 2. Native Detection & Environment Adoption
Because desktop applications launched from graphical shells (like macOS Finder) often lack a fully populated `$PATH` or custom shell environment variables, Eleven adopts the user's login shell environment during startup [app/src/agents/detect.ts:25-38].

### Login Shell Adoption
`adoptLoginShell()` spawns the user's shell (`/bin/zsh` by default) with interactive and login flags (`-ilc`) to extract values for variables such as `PATH`, `GHIDRA_INSTALL_DIR`, `JAVA_HOME`, and `ELEVEN_REA` [app/src/agents/detect.ts:14-38].

```
┌─────────────────────────────┐
| Natural Language Concept:   |
| "Desktop App Environment"   |
└──────────────┬──────────────┘
               │ invokes
               ▼
┌─────────────────────────────┐
| Code Entity:                |
| adoptLoginShell()           |
| [app/src/agents/detect.ts]  |
└──────────────┬──────────────┘
               │ parses stdout for __PATH__ etc.
               ▼
┌─────────────────────────────┐
| Runtime Modification:       |
| process.env insertion       |
└─────────────────────────────┘
```

Sources:
- `app/src/agents/detect.ts:14-38`

### Binary Verification & Heuristics
When scanning local storage for installed agent CLIs, `detectInstalled()` iterates over the registry and runs `detectOne()` [app/src/agents/detect.ts:123-149]. Standalone installations under home directories are checked via `standaloneAcp()` [app/src/agents/detect.ts:113-117]. 

For binary distributions, `looksLike()` executes the discovered binary with `--help` and checks whether stdout/stderr matches expected keyword heuristics derived from the agent's name and ID, preventing name collisions with unrelated binaries [app/src/agents/detect.ts:89-106].

Sources:
- `app/src/agents/detect.ts:1-174`
- `app/tests/agent-detect.test.ts:1-41`

---

## 3. CLIs & Native Commands Mapping
Eleven maintains explicit configuration mappings for agents that expose native command-line binaries or dedicated ACP adapter paths [app/src/agents/clis.ts:1-19].

| Registry ID | Native CLI (`AGENT_CLI`) | Standalone ACP Path (`AGENT_ACP_CLI`) |
| :--- | :--- | :--- |
| `claude-acp` | `claude` | — |
| `codex-acp` | `codex` | — |
| `grok-build` | `grok` | `[".grok", "bin", "grok"]` (args: `["agent", "stdio"]`) [app/src/agents/clis.ts:17] |
| `antigravity-acp` | `agy` | — |
| `gemini` | `gemini` | — |

Sources:
- `app/src/agents/clis.ts:1-19`

---

## 4. Preferences, Picks & State Persistence
User configurations like selected models, reasoning effort levels, and execution flags are preserved across agent sessions using the `picks` subsystem [app/src/agents/picks.ts:9-40].

### Persistence Flow
`savedPicks(agentId)` reads from `agent-picks.json` via Zod schema validation [app/src/agents/picks.ts:11-28]. When users modify options in the UI, `rememberPick(agentId, optionId, value)` serializes the updated record to the application support directory [app/src/agents/picks.ts:30-39].

```
┌─────────────────────────────┐
| Natural Language Concept:   |
| "Remember my Model Choice"  |
└──────────────┬──────────────┘
               │ triggers
               ▼
┌─────────────────────────────┐
| Code Entity:                |
| rememberPick()              |
| [app/src/agents/picks.ts]   |
└──────────────┬──────────────┘
               │ writes to
               ▼
┌─────────────────────────────┐
| Storage Entity:             |
| supportPath("agent-picks.json")|
└─────────────────────────────┘
```

Sources:
- `app/src/agents/picks.ts:1-40`
- `app/tests/agent-picks.test.ts:1-37`

---

## 5. Agent Tool Labeling & Descriptions
During active chat threads and MCP tool execution, Eleven translates raw tool identifiers and inputs into localized, human-readable UI elements via `app/src/agents/describe.ts` [app/src/agents/describe.ts:1-88].

### Tool Mapping & Formatting
The `describe()` and `doing()` functions look up tool signatures in the `LABELS` registry mapping internal identifiers (such as `procedure_pseudo_code`, `list_strings`, or `search_strings`) to translation keys and argument formatters [app/src/agents/describe.ts:5-23, app/src/agents/describe.ts:74-88]. Shell commands invoked directly by agents are extracted and displayed with code-styled formatting [app/src/agents/describe.ts:47-66].

Sources:
- `app/src/agents/describe.ts:1-88`
- `app/tests/describe.test.ts:1-27`

---

# Page: Agent Sessions & Permissions

# Agent Sessions & Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/agents/goals.ts](app/src/agents/goals.ts)
- [app/src/agents/permissions.ts](app/src/agents/permissions.ts)
- [app/src/agents/session.ts](app/src/agents/session.ts)
- [app/src/bridge/handlers.ts](app/src/bridge/handlers.ts)
- [app/src/bridge/mcp.ts](app/src/bridge/mcp.ts)
- [app/src/bridge/protocol.ts](app/src/bridge/protocol.ts)
- [app/src/chat/useThread.ts](app/src/chat/useThread.ts)
- [app/src/debug/live.ts](app/src/debug/live.ts)
- [app/src/workbench/useAgentView.ts](app/src/workbench/useAgentView.ts)
- [app/tests/goals.test.ts](app/tests/goals.test.ts)
- [app/tests/m4-bridge.test.tsx](app/tests/m4-bridge.test.tsx)
- [app/tests/m9-agent-debug.test.ts](app/tests/m9-agent-debug.test.ts)

</details>



This page covers the technical architecture of agent sessions within Eleven, detailing how the Agent Client Protocol (ACP) process is managed, how Model Context Protocol (MCP) servers are dynamically provisioned, how tool families are scoped to target formats, how permissions and read-only checks are enforced, and how interactive goal controls operate.

---

## 1. AgentSession Architecture & ACP Process

The agent session lifecycle is managed through the `AgentSession` layer, which interfaces with external AI agents via the `@agentclientprotocol/sdk`. It handles process spawning, environment variable inheritance, tool server injection, and event translation.

When a chat thread starts or resumes, `AgentSession` launches the configured agent binary or wrapper, passing necessary environment variables (`PASS_THROUGH_ENV`) and injecting standard Model Context Protocol (MCP) servers. The session coordinates asynchronous message streams, permission callbacks, and streaming tool calls.

```mermaid
graph TD
  UserPrompt["User Prompt Space"] -->|calls| UseThread["useThread.ts: firstPrompt()"]
  UseThread -->|spawns| AgentSession["session.ts: AgentSession"]
  AgentSession -->|configures| McpServer["session.ts: toolServers()"]
  McpServer -->|exposes| ReaServer["session.ts: reaServer()"]
  McpServer -->|exposes| ElevenServer["session.ts: elevenServer()"]

  sub-graph "Code Entity Space"
    UseThread
    AgentSession
    McpServer
    ReaServer
    ElevenServer
  end

  classDef default stroke:#000,fill:#fff;
```
*Sources: `app/src/agents/session.ts:36-138` [app/src/agents/session.ts:36-138](), `app/src/chat/useThread.ts:31-100` [app/src/chat/useThread.ts:31-100]()*

---

## 2. MCP Server Provisioning & Tool Families

Eleven provisions multiple MCP servers for each agent session depending on the target binary format, user configuration, and system paths. These servers are defined in `app/src/agents/session.ts:96-104` [app/src/agents/session.ts:96-104]().

### Tool Families Scoping
To optimize context window usage and prevent inappropriate tool execution, Eleven restricts available tool families based on file characteristics (`reaToolFamilies`):

| Target Type | Condition (`file`) | Enabled Tool Families |
| :--- | :--- | :--- |
| **Generic / Null** | `file === null` | `[NATIVE_FAMILIES, android, apktool, electron, browser]` [app/src/agents/session.ts:54-54]() |
| **Android APK / DEX** | `isAndroidCode(file)` | `[NATIVE_FAMILIES, android, apktool, adb, jeb, flutter]` [app/src/agents/session.ts:44-44](), [app/src/agents/session.ts:55-55]() |
| **Electron App** | `isElectronApp(file)` | `[NATIVE_FAMILIES, electron, browser, javascript-runtime]` [app/src/agents/session.ts:45-45](), [app/src/agents/session.ts:56-56]() |
| **Native Binary** | Default / ELF / Mach-O / PE | `NATIVE_FAMILIES` (`direct`, `enhanced`, `native`, `artifact`, `session`, `application`, `frida`) [app/src/agents/session.ts:43-43](), [app/src/agents/session.ts:57-57]() |

### Provisioned Servers
1. **`eleven-rea` (`reaServer`)**: Exposes binary analysis capabilities backed by Ghidra/Rizin. Passes environment knobs from `reaEnv()` and enforces the compact output profile (`REA_MCP_OUTPUT_SCHEMA_PROFILE = compact`) [app/src/agents/session.ts:61-69]().
2. **`eleven` (`elevenServer`)**: Exposes application-level controls via IPC socket (`BRIDGE_ENV`), allowing agents to manipulate the active view, annotate code, rename functions, and control debugging [app/src/agents/session.ts:134-138](), [app/src/bridge/mcp.ts:44-97]().
3. **IDA Server (`idaServer`)**: Optional fallback or external provider configured via `idaPath` or `REA_IDA_MCP_CONFIG` [app/src/agents/session.ts:77-88]().
4. **Custom Servers (`customServer`)**: User-defined custom MCP servers from settings [app/src/agents/session.ts:91-94]().

```mermaid
graph TD
  TargetFile["Target Binary File"] -->|checked by| CheckFunc["session.ts: reaToolFamilies()"]
  CheckFunc -->|Android| AndroidFam["ANDROID_FAMILIES"]
  CheckFunc -->|Electron| ElectronFam["ELECTRON_FAMILIES"]
  CheckFunc -->|Native| NativeFam["NATIVE_FAMILIES"]
  
  AndroidFam --> ReaServer["session.ts: reaServer()"]
  ElectronFam --> ReaServer
  NativeFam --> ReaServer
  
  ReaServer -->|starts with flag| SelfServer["session.ts: selfServer()"]

  sub-graph "Code Entity Space"
    CheckFunc
    AndroidFam
    ElectronFam
    NativeFam
    ReaServer
    SelfServer
  end

  classDef default stroke:#000,fill:#fff;
```
*Sources: `app/src/agents/session.ts:43-69` [app/src/agents/session.ts:43-69]()*

---

## 3. Permission System, Read-Only Rules & Suggestion Fallbacks

Tool execution permissions are governed by `app/src/agents/permissions.ts` [app/src/agents/permissions.ts:1-55](). Eleven classifies incoming tool calls from MCP servers into specific permission categories and determines whether they are read-only or require user authorization.

### Tool Classification & Read-Only Evaluation
- **`reaToolName(tool)`**: Extracts the underlying REA tool name by stripping prefixes like `mcp__eleven-rea__` or `eleven-rea_` [app/src/agents/permissions.ts:12-15]().
- **`isReadOnly(tool)`**: Determines whether a tool execution is safe without prompting the user. REA tools prefixed with inspection categories (`open_binary`, `read_`, `search_`, `procedure_`, etc.) and Eleven view tools are classified as read-only [app/src/agents/permissions.ts:50-55]().
- **`permissionTool(tool)`**: Maps a tool to its corresponding settings permission row (`view`, `rename`, `notes`, `patch`, `gpu`, `debug`, `shell`, `read`) [app/src/agents/permissions.ts:43-47]().
- **`onlySuggests(tool, reviewAgentEdits)`**: Checks if a mutation tool should automatically file a suggestion for review rather than prompting for immediate execution [app/src/agents/permissions.ts:29-33]().

```mermaid
graph TD
  ToolCall["Incoming Tool Call"] -->|parsed by| CheckName["permissions.ts: reaToolName() / elevenToolName()"]
  CheckName -->|evaluated by| ReadOnly["permissions.ts: isReadOnly()"]
  ReadOnly -->|True| AllowExec["Auto-Execute (Read-Only)"]
  ReadOnly -->|False| CheckSuggest["permissions.ts: onlySuggests()"]
  CheckSuggest -->|True| FileProposal["File Suggestion for Review"]
  CheckSuggest -->|False| PromptUser["Prompt User Permission"]

  sub-graph "Code Entity Space"
    CheckName
    ReadOnly
    CheckSuggest
  end

  classDef default stroke:#000,fill:#fff;
```
*Sources: `app/src/agents/permissions.ts:12-55` [app/src/agents/permissions.ts:12-55]()*

---

## 4. Goals & Interactive Control Commands

Certain agents (such as Codex ACP) support out-of-band goal control commands sent during an active execution turn. Eleven parses user chat messages for goal directives using `goalControl` [app/src/agents/goals.ts:4-8]().

- **Supported Actions**: `/goal pause` and `/goal clear` (case-insensitive) [app/src/agents/goals.ts:6-7]().
- **Agent Specificity**: Restricted to `codex-acp`; other agents ignore these inline directives [app/src/agents/goals.ts:5-5](), [app/src/agents/goals.ts:8]().

```typescript
// Example rule pattern in goals.ts
export function goalControl(agentId: string, text: string): GoalControl | null {
  if (agentId !== "codex-acp") return null;
  const action = /^\/goal\s+(pause|clear)$/i.exec(text.trim())?.[1]?.toLowerCase();
  return action === "pause" || action === "clear" ? action : null;
}
```
*Sources: `app/src/agents/goals.ts:1-9` [app/src/agents/goals.ts:1-8]()*

---

# Page: Chat Threads & UI

# Chat Threads & UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/agents/attachments.ts](app/src/agents/attachments.ts)
- [app/src/agents/events.ts](app/src/agents/events.ts)
- [app/src/agents/translate.ts](app/src/agents/translate.ts)
- [app/src/chat/Composer.tsx](app/src/chat/Composer.tsx)
- [app/src/chat/MessageRow.tsx](app/src/chat/MessageRow.tsx)
- [app/src/chat/MessageView.tsx](app/src/chat/MessageView.tsx)
- [app/src/chat/ThreadName.tsx](app/src/chat/ThreadName.tsx)
- [app/src/chat/streamBuffer.ts](app/src/chat/streamBuffer.ts)
- [app/src/chat/thread.ts](app/src/chat/thread.ts)
- [app/src/components/Markdown.tsx](app/src/components/Markdown.tsx)
- [app/src/components/code.tsx](app/src/components/code.tsx)
- [app/src/workbench/LiveThread.tsx](app/src/workbench/LiveThread.tsx)
- [app/src/workbench/ask/AskThread.tsx](app/src/workbench/ask/AskThread.tsx)
- [app/tests/chat-stream.test.tsx](app/tests/chat-stream.test.tsx)
- [app/tests/past-chats.test.tsx](app/tests/past-chats.test.tsx)
- [app/tests/thread.test.ts](app/tests/thread.test.ts)

</details>



The chat threads and user interface subsystem (`app/src/chat/`) governs interactive agent conversations, state management via reducers, token streaming buffers, input composition, target/file attachments, mentions, and message rendering.

---

## 1. Thread State Model & Reducer

The conversation state is modeled as an immutable `ThreadState` managed by `threadReducer` located in `[app/src/chat/thread.ts:58-90]`. It tracks active messages, agent presence, canvas tabs, plan progress, slash commands, session options, usage counters, and message queues.

### State Structures and Actions

- **`ThreadState`**: Contains `messages`, `agent` (`AgentStatus`), `tabs` (`CanvasTab[]`), `plan`, `commands`, `options`, `usage`, `queue`, and `opened` counters `[app/src/chat/thread.ts:58-71]`.
- **`Message`**: Can be one of four kinds:
  - `user`: User text input, timestamp, and optional `attachments` `[app/src/chat/thread.ts:29]`.
  - `agent`: A completed or running turn containing `blocks` (`Block[]`), timers, and `TurnOutcome` (`[app/src/chat/thread.ts:30]()`).
  - `permission`: A prompt for tool execution approval with choices and state `[app/src/chat/thread.ts:32-38]()`.
  - `note`: System or status notice with a tone (`info` or `error`) `[app/src/chat/thread.ts:39]()`.
- **`Block`**: Structured within agent turns as `text`, `thought`, or `tool` (`Step`) `[app/src/chat/thread.ts:19-22]`.
- **`ThreadAction`**: Dispatched actions ranging from `starting`, `sent`, `queued`, `event`, `answered`, `note`, `reset`, to tab operations (`openTab`, `openText`, `closeCanvas`) `[app/src/chat/thread.ts:73-90]`.

Slash commands are recognized via `isCommand` checks `[app/src/chat/thread.ts:109-111]`, ensuring text beginning with `/` followed by word characters triggers command parsing rather than standard prose.

```mermaid
title "Chat State Management and Reducer Data Flow"
graph TD
    UI["Composer / LiveThread"] -->|Dispatches| TA["ThreadAction"]
    TA -->|Processed by| TR["threadReducer (app/src/chat/thread.ts)"]
    TR -->|Updates| TS["ThreadState"]
    TS -->|Renders| MV["MessageView / MessageRow"]
    
    subclass TR codeEntity
    subclass TS codeEntity
```

**Sources:** `[app/src/chat/thread.ts:1-115]`, `[app/tests/thread.test.ts:30-92]()`

---

## 2. Stream Buffer Optimization

High-frequency streaming events (such as incremental tokens or thought chunks) are optimized using a stream buffer defined in `[app/src/chat/streamBuffer.ts:8-42]()`. 

### Implementation Details

- **`createStreamBuffer`**: Instantiates a stream buffer with a default debounce delay of 50ms (`[app/src/chat/streamBuffer.ts:14]()`).
- **Coalescing**: Incoming `text` or `thought` events of the same kind are concatenated into pending buffers (`[app/src/chat/streamBuffer.ts:32-37]()`).
- **Immediate Flushing**: Non-text events (e.g., tool calls, permissions, turn endings) or switches in event kind automatically flush any held buffer before applying the new event (`[app/src/chat/streamButton.ts:26-30]`, `[app/tests/chat-stream.test.tsx:47-57]()`).
- **`useStreamBuffer` Hook**: React hook wrapper that ensures pending text is flushed upon component unmounting (`[app/src/chat/streamBuffer.ts:44-52]`, `[app/tests/chat-stream.test.tsx:68-76]()`).

```mermaid
title "Stream Buffer Event Coalescing Pipeline"
graph TD
    IncomingEvent["AgentEvent (text/thought/tool)"] --> CheckKind{"Event kind == text or thought?"}
    CheckKind -- Yes --> MergeBuffer["Concatenate text into pending buffer"]
    MergeBuffer --> Timer{"Timer active?"}
    Timer -- No --> SetTimer["Set setTimeout for delay ms"]
    Timer -- Yes --> Wait["Wait for next push or timeout"]
    CheckKind -- No --> FlushExisting["Flush pending buffer immediately"]
    FlushExisting --> ApplyNow["Apply event directly via apply()"]
    SetTimer --> Timeout["Timeout fires -> flush()"]
    Timeout --> ApplyBuffered["Apply merged event via apply()"]
```

**Sources:** `[app/src/chat/streamBuffer.ts:1-52]`, `[app/tests/chat-stream.test.tsx:1-76]()`

---

## 3. Composer & Input Handling

The `Composer` component (`[app/src/chat/Composer.tsx:29]`) manages message authoring across multiple placement surfaces (`landing`, `conversation`, and `dock`).

### Key Capabilities

- **Attachments**: Manages file additions via `attachmentFor` and validation via `canAttach` (`[app/src/chat/Composer.tsx:25-27]`, `[app/agents/attachments.ts]()`).
- **Mentions**: Indexes and resolves project mentions via `indexMentions` and `MentionPicker` (`[app/src/chat/Composer.tsx:15-16]()`).
- **Command Palette**: Integrates quick commands through `CommandPalette` (`[app/src/chat/Composer.tsx:13]()`).
- **Target Selection**: Displays active binary targets (`Target`) with removal and quick-opening support (`[app/src/chat/Composer.tsx:7-8]`, `[app/src/chat/Composer.tsx:100-115]()`).

**Sources:** `[app/src/chat/Composer.tsx:1-124]()`

---

## 4. Message Rendering: MessageView, MessageRow & LiveThread

Messages are structured and rendered via memoized components to prevent unnecessary re-renders during high-frequency token updates.

### Component Breakdown

- **`MessageRow`**: Memoized wrapper (`[app/src/chat/MessageRow.tsx:27-47]`) utilizing `useRowActions` to stabilize callback references across chat stream updates (`[app/src/chat/MessageRow.tsx:16-24]()`).
- **`MessageView`**: Handles rendering logic for user messages, agent markdown outputs, tool executions, and permission modals (`[app/src/chat/MessageView.tsx:1-480]()`). It uses `Markdown` and `FencedCode` components for syntax-highlighted code blocks (`[app/src/components/Markdown.tsx:35-73]()`).
- **`LiveThread`**: Renders messages inside a virtual list (`virtual-list`) with tail-following behavior (`[app/src/workbench/LiveThread.tsx:12-44]()`).

```mermaid
title "Message Rendering Entity Tree"
graph TD
    LT["LiveThread (app/src/workbench/LiveThread.tsx)"] -->|Maps over messages| MR["MessageRow (app/src/chat/MessageRow.tsx)"]
    MR -->|Memoized View| MV["MessageView (app/src/chat/MessageView.tsx)"]
    MV -->|Renders text| MD["Markdown (app/src/components/Markdown.tsx)"]
    MD -->|Fenced Blocks| FC["FencedCode"]
    FC -->|Syntax Tokenization| TK["tokenize (app/src/components/code.tsx)"]

    subclass LT codeEntity
    subclass MR codeEntity
    subclass MV codeEntity
    subclass TK codeEntity
```

**Sources:** `[app/src/chat/MessageRow.tsx:1-47]`, `[app/src/chat/MessageView.tsx:1-150]`, `[app/src/workbench/LiveThread.tsx:1-44]`, `[app/src/components/Markdown.tsx:35-73]`

---

# Page: Bridge & MCP Tool Server

# Bridge & MCP Tool Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/agents/permissions.ts](app/src/agents/permissions.ts)
- [app/src/bridge/handlers.ts](app/src/bridge/handlers.ts)
- [app/src/bridge/mcp.ts](app/src/bridge/mcp.ts)
- [app/src/bridge/protocol.ts](app/src/bridge/protocol.ts)
- [app/src/bridge/reaProxy.ts](app/src/bridge/reaProxy.ts)
- [app/src/debug/live.ts](app/src/debug/live.ts)
- [app/src/lib/process.ts](app/src/lib/process.ts)
- [app/src/lib/reaper.ts](app/src/lib/reaper.ts)
- [app/src/workbench/useAgentView.ts](app/src/workbench/useAgentView.ts)
- [app/tests/fixtures/processOwner.ts](app/tests/fixtures/processOwner.ts)
- [app/tests/m4-bridge.test.tsx](app/tests/m4-bridge.test.tsx)
- [app/tests/m9-agent-debug.test.ts](app/tests/m9-agent-debug.test.ts)
- [app/tests/process-cleanup.test.ts](app/tests/process-cleanup.test.ts)
- [docs/mcp-tools.md](docs/mcp-tools.md)
- [docs/skills.md](docs/skills.md)

</details>



## Purpose & Scope

The Bridge and Model Context Protocol (MCP) subsystem allows external AI agents (such as Claude or other ACP-compliant clients) to interact programmatically with a running instance of Eleven. It bridges the gap between natural language agent prompts and Eleven's internal analysis state, project databases, and workbench views. 

This page covers the IPC bridge protocol [app/src/bridge/protocol.ts](), the Eleven MCP tool server implementation [app/src/bridge/mcp.ts](), request handlers [app/src/bridge/handlers.ts](), the REA proxy [app/src/bridge/reaProxy.ts](), and workbench view synchronization (`useAgentView.ts`).

Sources: `app/src/bridge/protocol.ts`, `app/src/bridge/mcp.ts`, `app/src/bridge/handlers.ts`, `app/src/bridge/reaProxy.ts`

---

## 1. IPC Protocol & Bridge Server

Eleven runs a local Inter-Process Communication (IPC) server that communicates via platform-specific sockets: Unix domain sockets on macOS/Linux (`bridge-<pid>.sock` inside the cache root) and named pipes on Windows (`\\.\pipe\eleven-bridge-<pid>`) [app/src/bridge/protocol.ts:21-23](). 

Environment variables are passed to spawned agent processes to establish the IPC channel:
- `ELEVEN_BRIDGE`: Path to the local domain socket or named pipe [app/src/bridge/protocol.ts:4]().
- `ELEVEN_AGENT`: Identifier of the calling agent [app/src/bridge/protocol.ts:6]().
- `ELEVEN_CHAT`: Current chat session identifier [app/src/bridge/protocol.ts:8]().

Communication uses line-delimited JSON objects matching the `BridgeRequest` and `BridgeReply` types [app/src/bridge/protocol.ts:17-19]().

```mermaid
graph TD
    subgraph "Agent Process"
        A["mcp.ts"] -->|"connect(BRIDGE_ENV)"| B["Local Socket / Named Pipe"]
    end
    subgraph "Eleven Desktop App"
        B -->|"BridgeRequest"| C["bridgeHandler in handlers.ts"]
        C -->|"Project Updates & UI Actions"| D["Project & Workbench State"]
        D -->|"BridgeReply"| B
    end
```
*Figure 1: IPC Bridge Architecture connecting external MCP agents to Eleven's event/state handlers.*

Sources: `app/src/bridge/protocol.ts`

---

## 2. MCP Tool Server (`mcp.ts`)

The `runMcp()` function initializes an MCP server via `@modelcontextprotocol/sdk/server/mcp.js` [app/src/bridge/mcp.ts:3-45](). It exposes tools to connected agents using Zod-backed input validation schemas [app/src/bridge/mcp.ts:5](). 

When an agent invokes a tool, `run()` wraps the request into a `BridgeRequest`, writes it over the local socket connection managed by `ask()`, and parses the response [app/src/bridge/mcp.ts:15-41](). Sensitive paths in responses are scrubbed using `hidePaths()` before returning results to agents [app/src/bridge/privacy.ts]().

Key tool categories exposed by `mcp.ts`:
- **Navigation & Views**: `open_function`, `current_view`, `set_view` [app/src/bridge/mcp.ts:46-56]()
- **Annotations & Project State**: `rename_function`, `add_note`, `add_comment`, `bookmark`, `set_code_type`, `set_number_format`, `list_marks` [app/src/bridge/mcp.ts:57-87]()
- **Analysis & Debugging**: `gpu_profile`, `debug_start`, `debug_state`, `propose_patch` [app/src/bridge/mcp.ts:73-96]()

Sources: `app/src/bridge/mcp.ts`, `app/src/bridge/privacy.ts`

---

## 3. Request Handlers (`handlers.ts`)

The `bridgeHandler` function processes incoming `BridgeTool` requests against the active application target and project context [app/src/bridge/handlers.ts:60-62](). 

Edits made by agents are wrapped through `agentEdit()` [app/src/bridge/handlers.ts:51-58](). If user settings require agent edit reviews (`reviewAgentEdits`), changes are filed as proposals via `propose()` rather than immediately mutating project state [app/src/bridge/handlers.ts:52-57](). Otherwise, `updateProject()` applies the modification directly under the agent's `Author` identity [app/src/bridge/handlers.ts:52-54]().

```mermaid
graph TD
    A["BridgeTool Call"] --> B{{"reviewAgentEdits enabled?"}}
    B -- "Yes" --> C["propose() -> Changes Tab"]
    B -- "No" --> D["updateProject() -> Direct Apply"]
    C --> E["User Review & Acceptance"]
    D --> F["Project Database Updated"]
```
*Data Flow: Agent-driven annotations and patch proposals passing through `bridgeHandler` and `agentEdit`.*

Sources: `app/src/bridge/handlers.ts`, `app/src/engine/edits.ts`, `app/src/engine/history.ts`

---

## 4. REA Proxy (`reaProxy.ts`)

The REA (Reverse-Engineering Assistant) proxy (`runReaProxy()`) acts as an intermediary MCP server that wraps the underlying binary analysis engine (such as Ghidra or Rizin via REA) [app/src/bridge/reaProxy.ts:31](). 

It intercepts tool calls from agents to prevent direct modifications that bypass Eleven's project store. `ELEVEN_OWNED` defines specific upstream tools (like `set_address_name`, `set_comment`, and `set_bookmark`) that are intercepted and refused [app/src/bridge/reaProxy.ts:12-24](). Agents are instructed to use Eleven's equivalent tools instead [app/src/bridge/reaProxy.ts:22-24]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Tool Request"] --> B["runReaProxy() in reaProxy.ts"]
    end
    subgraph "Code Entity Space"
        B --> C{{"Is tool in ELEVEN_OWNED map?"}}
        C -- "Yes" --> D["refusal() -> Redirect to Eleven Tool"]
        C -- "No" --> E["rea.callTool() -> Forward to Ghidra/REA Engine"]
    end
```
*Figure 2: REA Proxy tool interception bridging agent requests to internal REA engine capabilities.*

Sources: `app/src/bridge/reaProxy.ts`, `app/src/engine/rea.ts`

---

## 5. Agent View Integration (`useAgentView.ts`)

The `useAgentView` hook manages synchronization between agent-driven navigation commands and the workbench display. When an agent invokes `open_function` [app/src/bridge/mcp.ts:46](), the thread coordinator updates the active procedure and notifies the workbench layout engine to focus the appropriate code view, ensuring the user's display tracks the agent's context.

Sources: `app/src/workbench/useAgentView.ts`, `app/src/bridge/handlers.ts`

---

# Page: Skills & Playbooks

# Skills & Playbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/skills/decompile/SKILL.md](app/skills/decompile/SKILL.md)
- [app/skills/name-functions/SKILL.md](app/skills/name-functions/SKILL.md)
- [docs/mcp-tools.md](docs/mcp-tools.md)
- [docs/skills.md](docs/skills.md)

</details>



## Purpose and Scope

The Skills & Playbooks subsystem (`app/skills`) provides structured reverse-engineering workflows executed by ACP (Agent Client Protocol) agents. Skills are defined as Markdown files (`SKILL.md`) containing YAML frontmatter and instructional text. When invoked via the composer or command palette, Eleven injects these instructions into the active agent session, enabling automated analysis using Model Context Protocol (MCP) tool servers [docs/skills.md:1-4]().

---

## Skill Definition & Storage Architecture

Skills reside in bundled assets or user-configured directories. Each skill is encapsulated in a directory containing a single `SKILL.md` file [docs/skills.md:20-22]().

### Frontmatter and Parsing
Every `SKILL.md` begins with YAML frontmatter specifying metadata:
- `name`: The identifier used for invocation and listing [docs/skills.md:40]().
- `description`: A single-line summary displayed in the UI [docs/skills.md:41]().
- The Markdown body contains procedural instructions sent directly to the agent (up to 8,000 characters) [docs/skills.md:42]().

### Directory Locations and Overrides
Eleven loads built-in skills from internal paths and user-defined skills from `~/Library/Application Support/Eleven/skills/` (or the folder configured under **Settings > Skills**) [docs/skills.md:18,38](). If a user-created skill matches the name of a built-in skill, the user version overrides the default [docs/skills.md:40]().

```mermaid
graph TD
    UserDir["~/Library/Application Support/Eleven/skills/"] -->|Scans| Loader[FilesystemLoader]
    BuiltinDir["app/skills/"] -->|Bundles| Loader
    Loader -->|Parses Frontmatter| Reg[SkillRegistry]
    Reg -->|Overrides Conflicts| UI[Settings & Palette UI]

    classDef default stroke:#000,fill:none;
```
*Sources: [docs/skills.md:18-43]()*

---

## Core Playbooks Analysis

Eleven ships with built-in playbooks designed to standardize complex reverse-engineering tasks. Two primary examples are `decompile` and `name-functions`.

### The `decompile` Playbook
The `decompile` skill (`app/skills/decompile/SKILL.md`) guides an agent to manually reconstruct clean C source code from lower-level engine outputs when a dedicated decompiler plugin is unavailable [app/skills/decompile/SKILL.md:1-8]().

1. The agent calls `current_view` via the `eleven` MCP server to inspect the active focus [app/skills/decompile/SKILL.md:10]().
2. It fetches pseudocode or assembly using `procedure_pseudo_code` or `procedure_assembly` [app/skills/decompile/SKILL.md:11]().
3. It inspects cross-references via `procedure_callers` and `procedure_callees` [app/skills/decompile/SKILL.md:13]().
4. It outputs clean C with inferred structures and types, marks uncertainties with `/* ? */`, applies `rename_function`, and adds context using `add_note` [app/skills/decompile/SKILL.md:16-18]().

### The `name-functions` Playbook
The `name-functions` skill (`app/skills/name-functions/SKILL.md`) addresses stripped binaries by selectively renaming boilerplate `FUN_` symbols to descriptive names [app/skills/name-functions/SKILL.md:1-8]().

1. Retrieves procedure counts and lists using `list_procedures` and `current_view` [app/skills/name-functions/SKILL.md:10]().
2. Targets entry points, exported symbols, string references (`list_strings` / `search_strings`), and functions calling critical imports [app/skills/name-functions/SKILL.md:12-14]().
3. Iteratively reads procedures, invokes `rename_function`, and documents behavior with `add_note` [app/skills/name-functions/SKILL.md:15]().

```mermaid
graph TD
    Trigger["User Types /decompile or /name-functions"] --> PromptInjection[Inject SKILL.md Body into Agent Context]
    PromptInjection --> AgentExec[ACP Agent Execution]
    AgentExec -->|Calls MCP| ElevenServer[eleven MCP Server]
    ElevenServer --> CurrentView[current_view]
    ElevenServer --> ProcPseudo[procedure_pseudo_code]
    ElevenServer --> RenameFn[rename_function]
    ElevenServer --> AddNote[add_note]

    classDef default stroke:#000,fill:none;
```
*Sources: [app/skills/name-functions/SKILL.md:1-18](), [app/skills/decompile/SKILL.md:1-20](), [docs/skills.md:5-18]()*

---

## Execution & Tool Interfacing

Skills bridge natural language commands with structured MCP tool execution. When a user types `/` in the composer or opens the ⌘K palette, Eleven formats the selected skill's body and appends any user-provided arguments [docs/skills.md:3]().

The agent executes these instructions utilizing two core tool namespaces provided by Eleven:
- `eleven`: Drives window state, opens procedures, switches views, and records annotations (`rename_function`, `add_note`, `add_comment`, `bookmark`, `propose_patch`) [docs/mcp-tools.md:14-145]().
- `eleven-rea`: Exposes underlying analysis engine primitives (REA) while filtering out direct state-mutating calls that bypass the Eleven project transaction log [docs/mcp-tools.md:146-160]().

```mermaid
graph TD
    NLSpace["Natural Language Space: /decompile /name-functions"] -->|Parsed by| ComposerUI["Composer & ⌘K Palette UI"]
    ComposerUI -->|Dispatches instruction| ACPSession["ACP Agent Session"]
    ACPSession -->|Invokes Tool| ElevenMcp["eleven MCP Server"]
    ElevenMcp -->|Executes Code Entity| TargetBinary["Binary Analysis Target State"]
    
    classDef default stroke:#000,fill:none;
```
*Sources: [docs/skills.md:3](), [docs/mcp-tools.md:12-160]()*

---

## Sources

- [app/skills/name-functions/SKILL.md:1-18]()
- [app/skills/decompile/SKILL.md:1-20]()
- [docs/skills.md:1-49]()
- [docs/mcp-tools.md:1-162]()

---

# Page: GPU & ML Model Analysis

# GPU & ML Model Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/agents/launch.ts](app/src/agents/launch.ts)
- [app/src/chat/AgentPicker.tsx](app/src/chat/AgentPicker.tsx)
- [app/src/chat/OptionMenu.tsx](app/src/chat/OptionMenu.tsx)
- [app/src/debug/adapter.ts](app/src/debug/adapter.ts)
- [app/src/gpu/ModelView.tsx](app/src/gpu/ModelView.tsx)
- [app/src/gpu/ProfileView.tsx](app/src/gpu/ProfileView.tsx)
- [app/src/gpu/ShaderView.tsx](app/src/gpu/ShaderView.tsx)
- [app/src/gpu/metal.ts](app/src/gpu/metal.ts)
- [app/src/gpu/trace.ts](app/src/gpu/trace.ts)
- [app/src/workbench/Inspector.tsx](app/src/workbench/Inspector.tsx)

</details>



## Purpose and Scope

The GPU & ML Model Analysis subsystem provides dedicated visualization, disassembly, tracing, and tensor inspection tools for hardware acceleration targets and machine learning model weights. It bridges low-level compute workloads (such as Metal shaders, CUDA/HIP kernels, and LLVM/AIR IR) with high-level structural analysis of AI model formats (such as GGUF, ONNX, CoreML, and PyTorch pickles). 

This is a parent page providing a high-level overview. For deep technical details, see the child pages:
- [Shaders, Traces & Profiles](#5.1) — Covers Metal/trace/live capture, `ShaderView`, `ProfileView`, timelines, kernel rewrites, and compute parsers.
- [Model Formats (GGUF, ONNX, PyTorch)](#5.2) — Covers model loaders, fact extraction, `ModelView`, and model sidebar sections.

---

## Shader & Trace Architecture

The shader and profiling pipeline parses, disassembles, and inspects GPU binary assets and execution traces. Using external tools like Apple's `metal-objdump` (`[app/src/gpu/metal.ts:20-21]()`), the engine extracts AIR (Apple Intermediate Representation) and LLVM-style IR from compiled libraries (`[app/src/gpu/metal.ts:88-92]()`). Execution metrics and system traces (`[app/src/gpu/trace.ts:94-101]()`) are parsed to generate frame breakdowns, latency measurements, and optimization advice.

Title: Shader and Trace Subsystem Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        ShaderAnalysis["Shader Disassembly & IR"]
        TraceCapture["GPU System Trace & Profiling"]
    end

    subgraph CodeSpace["Code Entity Space"]
        MetalParser["metal.ts readMetalLibrary()"]
        TraceParser["trace.ts readGpuRun()"]
        ShaderUI["ShaderView.tsx CodeLinesOf()"]
        ProfileUI["ProfileView.tsx ProfileView"]
    end

    ShaderAnalysis --> MetalParser
    MetalParser --> ShaderUI
    TraceCapture --> TraceParser
    TraceParser --> ProfileUI
```
*Sources: [app/src/gpu/metal.ts:13-92](), [app/src/gpu/ShaderView.tsx:46-80](), [app/src/gpu/trace.ts:94-131](), [app/src/gpu/ProfileView.tsx:46-69]()*

For details on trace exports, live capture integration, and timeline rendering, see [Shaders, Traces & Profiles](#5.1).

---

## ML Model & Tensor Inspection

Model files loaded into Eleven undergo structural fact extraction, tensor layout categorization, and weight type distribution analysis (`[app/src/gpu/ModelView.tsx:68-101]()`). The workbench inspector dynamically inspects individual tensors, mapping their dimensions, data types, file offsets, and quantized block structures (`[app/src/workbench/Inspector.tsx:45-80]()`).

Title: ML Model Subsystem Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        ModelInspection["Model Layers & Weights Inspection"]
        TensorSelection["Tensor Details & Offsets"]
    end

    subgraph CodeSpace["Code Entity Space"]
        ModelRenderer["ModelView.tsx Layers() & Mix()"]
        TensorInspector["Inspector.tsx TensorInspector()"]
        FactExtraction["facts.ts modelFacts()"]
    end

    ModelInspection --> ModelRenderer
    ModelRenderer --> FactExtraction
    TensorSelection --> TensorInspector
```
*Sources: [app/src/gpu/ModelView.tsx:56-101](), [app/src/workbench/Inspector.tsx:45-80](), [app/src/gpu/models/facts.ts:1-12]() (external reference)*

For details on parsing GGUF/ONNX/pickle structures, metadata extraction, and tensor group categorization, see [Model Formats (GGUF, ONNX, PyTorch)](#5.2).

---

# Page: Shaders, Traces & Profiles

# Shaders, Traces & Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/agents/launch.ts](app/src/agents/launch.ts)
- [app/src/chat/AgentPicker.tsx](app/src/chat/AgentPicker.tsx)
- [app/src/chat/OptionMenu.tsx](app/src/chat/OptionMenu.tsx)
- [app/src/debug/adapter.ts](app/src/debug/adapter.ts)
- [app/src/gpu/ModelView.tsx](app/src/gpu/ModelView.tsx)
- [app/src/gpu/ProfileView.tsx](app/src/gpu/ProfileView.tsx)
- [app/src/gpu/ShaderView.tsx](app/src/gpu/ShaderView.tsx)
- [app/src/gpu/compute/cuda.ts](app/src/gpu/compute/cuda.ts)
- [app/src/gpu/compute/elf.ts](app/src/gpu/compute/elf.ts)
- [app/src/gpu/compute/hip.ts](app/src/gpu/compute/hip.ts)
- [app/src/gpu/compute/index.ts](app/src/gpu/compute/index.ts)
- [app/src/gpu/compute/msgpack.ts](app/src/gpu/compute/msgpack.ts)
- [app/src/gpu/kernelRewrite.ts](app/src/gpu/kernelRewrite.ts)
- [app/src/gpu/metal.ts](app/src/gpu/metal.ts)
- [app/src/gpu/trace.ts](app/src/gpu/trace.ts)
- [app/src/gpu/useGpu.ts](app/src/gpu/useGpu.ts)
- [app/src/workbench/Inspector.tsx](app/src/workbench/Inspector.tsx)

</details>



This leaf wiki page documents the GPU and compute analysis subsystem within Eleven. The scope encompasses Metal shader disassembly and inspection, system trace ingestion (`xctrace`), profile visualization (`ProfileView` and `Timeline`), shader code viewing (`ShaderView`), kernel rewriting annotations, and compute binary parsers supporting CUDA, HIP, ELF, and MessagePack-encoded metadata.

---

## 1. GPU Data Subsystem & Data Flow

The GPU data layer asynchronously ingests system captures, shader libraries, and execution metrics, projecting them into reactive React hooks for the workbench interface.

Data flows from external sources (such as `.metallib` files or `.trace` bundles) through source adapters into cached JSON structures and React state via `useGpuData` and associated hooks defined in `app/src/gpu/useGpu.ts` [app/src/gpu/useGpu.ts:1-31]().

```mermaid
graph TD
  Source["GpuSource"] -->|executable()| Exec["Executable Info"]
  Source -->|listLibraries()| Libs["Shader Libraries (.metallib)"]
  Source -->|listModels()| Models["Model Info"]
  Source -->|listRecordings()| Recs["Recordings (.trace)"]
  
  Libs --> Metal["app/src/gpu/metal.ts"]
  Recs --> Trace["app/src/gpu/trace.ts"]
  
  Metal -->|readMetalLibrary()| ShaderView["app/src/gpu/ShaderView.tsx"]
  Trace -->|readGpuRun()| ProfileView["app/src/gpu/ProfileView.tsx"]

  subD["Code Entity Space"]
  style subD fill:none,stroke:none
```
*Diagram 1: GPU subsystem data flow from raw asset ingestion to UI presentation components.*

Sources: `app/src/gpu/useGpu.ts` [app/src/gpu/useGpu.ts:1-31](), `app/src/gpu/metal.ts` [app/src/gpu/metal.ts:88-92](), `app/src/gpu/trace.ts` [app/src/gpu/trace.ts:94-101]().

---

## 2. Shader Inspection & Rewriting

Shader code is displayed and analyzed using `ShaderView` [app/src/gpu/ShaderView.tsx:46-80](), which parses instruction streams (such as PTX, LLVM IR, or AIR) and renders syntax-highlighted lines alongside compiler statistics and kernel rewrite notes (`KernelNote`).

### Key Classes and Functions

*   `IrLine`: Renders individual lines of shader IR or assembly, applying tone classifications (`plain`, `label`, `branch`, `call`, `comment`) via `toneOf` and `toneColor` [app/src/gpu/ShaderView.tsx:16-43](). It conditionally integrates line numbers, selection indicators, pin dots, and rewrite side-notes [app/src/gpu/ShaderView.tsx:46-71]().
*   `CodeLinesOf`: Splits raw shader source text into lines, associates ask threads via `useAskRows`, and positions `KernelNote` warnings on targeted line ranges [app/src/gpu/ShaderView.tsx:74-80]().
*   `STAT_NAME`: A localization map translating English stat descriptors (e.g., `"Registers"`, `"Shared memory"`, `"Wavefront"`, `"Largest workgroup"`) into `PlainId` keys for internationalized rendering [app/src/gpu/ShaderView.tsx:107-120]().

```mermaid
graph TD
  Input["Raw Shader IR / PTX"] --> CodeLines["CodeLinesOf() app/src/gpu/ShaderView.tsx:74"]
  CodeLines --> Split["Split by newline"]
  Split --> IrLine["IrLine() app/src/gpu/ShaderView.tsx:46"]
  
  IrLine --> Tone["toneOf() app/src/gpu/ShaderView.tsx:17"]
  Tone --> SyntaxCheck["Tokenize / Grammar Lookup"]
  
  IrLine --> NoteCheck["KernelNote lookup (notes map)"]
  NoteCheck --> Render["Rendered Row with Gutter, Code, & Notes"]

  subCode["Code Entity Space"]
  style subCode fill:none,stroke:none
```
*Diagram 2: Processing pipeline for shader instruction rows and rewrite annotations.*

Sources: `app/src/gpu/ShaderView.tsx` [app/src/gpu/ShaderView.tsx:1-129]().

---

## 3. Profiling, Tracing & Timelines

System performance traces and GPU frame captures are processed via Apple's `xctrace` utility [app/src/gpu/trace.ts:38-41]() and exposed through `ProfileView` [app/src/gpu/ProfileView.tsx:46-69]() and `Timeline`.

### Metrics and Analysis Pipeline

*   `readGpuRun`: Reads Metal System Trace directories, checks for cached `.eleven.json` exports, or invokes `exportGpuRun` to extract XML table structures via XPath queries [app/src/gpu/trace.ts:38-41,94-101]().
*   `findingsOf`: Computes aggregate GPU performance facts (`GpuFindings`), including frame times (`frameMs`), GPU execution duration (`gpuMs`), GPU busyness ratio (`busy`), inter-frame gaps (`gapMs`), and execution serialisation flags (`serial`), generating actionable optimization advice strings [app/src/gpu/trace.ts:60-79]().
*   `ProfileView`: Renders the profile header, timeline control via `Timeline`, execution statistics (`Stats`), and automated optimization suggestions (`Advice`) [app/src/gpu/ProfileView.tsx:46-69]().

Sources: `app/src/gpu/trace.ts` [app/src/gpu/trace.ts:1-192](), `app/src/gpu/ProfileView.tsx` [app/src/gpu/ProfileView.tsx:1-69]().

---

## 4. Compute Binary Parsers (CUDA, HIP, ELF & Msgpack)

Eleven incorporates specialized parsers for compiled compute binaries, allowing extraction of symbols, arguments, memory configurations, and architectural targets without running external runtime drivers.

### HIP and Offload Bundle Parsing

The HIP compute parser (`app/src/gpu/compute/hip.ts`) processes Clang offload bundles containing embedded AMDGPU code objects.

*   `bundleEntries`: Parses the `__CLANG_OFFLOAD_BUNDLE__` header format to extract target triples, offsets, and buffer sizes [app/src/gpu/compute/hip.ts:8-31]().
*   `unpackBundle`: Decompresses compressed offload bundles (`CCOB`) using zlib or zstd [app/src/gpu/compute/hip.ts:38-51]().
*   `hipKernels`: Unpacks AMDGPU ELF metadata notes (`NT_AMDGPU_METADATA`) using a MessagePack decoder (`app/src/gpu/compute/msgpack.ts`) to extract kernel symbols and execution properties [app/src/gpu/compute/hip.ts:63-75]().
*   `hipFunction`: Maps raw metadata into structured `ShaderFunction` representations containing hardware statistics (VGPRs, SGPRs, LDS, Scratch memory) and explicit argument bindings [app/src/gpu/compute/hip.ts:108-124]().

```mermaid
graph TD
  Buffer["Buffer Binary Input"] --> CheckBundle["bundleEntries() app/src/gpu/compute/hip.ts:18"]
  CheckBundle --> IsElf["isAmdCodeObject() app/src/gpu/compute/hip.ts:58"]
  IsElf --> ReadElf["readElf() app/src/gpu/compute/elf.ts"]
  ReadElf --> ExtractNotes["notes() / NT_AMDGPU_METADATA"]
  ExtractNotes --> UnpackMsg["unpack() MessagePack decoder"]
  UnpackMsg --> Kernels["hipKernels() app/src/gpu/compute/hip.ts:63"]
  Kernels --> BuildFn["hipFunction() app/src/gpu/compute/hip.ts:108"]

  subParsers["Code Entity Space"]
  style subParsers fill:none,stroke:none
```
*Diagram 3: Compute binary parsing pipeline for AMD/HIP offload bundles and ELF code objects.*

Sources: `app/src/gpu/compute/hip.ts` [app/src/gpu/compute/hip.ts:1-124](), `app/src/gpu/compute/elf.ts` [app/src/gpu/compute/elf.ts:1](), `app/src/gpu/compute/msgpack.ts` [app/src/gpu/compute/msgpack.ts:1]().

---

# Page: Model Formats (GGUF, ONNX, PyTorch)

# Model Formats (GGUF, ONNX, PyTorch)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/gpu/models/facts.ts](app/src/gpu/models/facts.ts)
- [app/src/gpu/models/gguf.ts](app/src/gpu/models/gguf.ts)
- [app/src/gpu/models/onnx.ts](app/src/gpu/models/onnx.ts)
- [app/src/gpu/types.ts](app/src/gpu/types.ts)
- [app/src/workbench/AgentPanel.tsx](app/src/workbench/AgentPanel.tsx)
- [app/src/workbench/GpuTabs.tsx](app/src/workbench/GpuTabs.tsx)
- [app/src/workbench/Header.tsx](app/src/workbench/Header.tsx)
- [app/src/workbench/StatusBar.tsx](app/src/workbench/StatusBar.tsx)
- [app/src/workbench/sidebar/ModelSections.tsx](app/src/workbench/sidebar/ModelSections.tsx)
- [app/tests/m2-navigation.test.tsx](app/tests/m2-navigation.test.tsx)
- [app/tests/m5-gpu.test.ts](app/tests/m5-gpu.test.ts)
- [app/tests/models.test.ts](app/tests/models.test.ts)
- [app/tests/rizin.test.ts](app/tests/rizin.test.ts)

</details>



## Purpose and Scope

Section 5.2 covers Eleven's native model inspection and analysis subsystem. Because Eleven operates as an agent-first reverse-engineering desktop application, its GPU and Machine Learning modules are designed to inspect model weights, protobuf graphs, serialization structures, and compute configurations statically—without requiring heavy runtime dependencies like PyTorch, ONNX Runtime, or native llama.cpp bindings. 

This page details the implementation of model file parsers (`gguf.ts`, `onnx.ts`, `pickle.ts`, `safetensors.ts`), metadata and facts extraction (`facts.ts`), and their integration into the GPUI workbench (`ModelView`, `ModelSections`, `ModelTab`, and model sidebar views).

---

## 1. Model Loaders & File Format Parsers

Eleven implements zero-dependency binary parsers in TypeScript to ingest various neural network weight and graph formats. These loaders extract tensor shapes, data types, file offsets, metadata key-value pairs, operator nodes, and security/execution risks.

### GGUF Loader (`gguf.ts`)
The GGUF format parser reads the binary header, architecture details, tensor information tables, and tokenizer configurations. It parses model metadata entries and identifies embedded prompt structures or chat templates.
* **Key functions**: `readGguf` [app/tests/models.test.ts:52](), `hiddenPrompt` [app/tests/models.test.ts:72]().

### ONNX Protobuf Parser (`onnx.ts`)
The ONNX parser implements a lightweight, hand-written protocol buffer decoder (`varint`, `fields`) to parse binary `.onnx` models without native protobuf libraries.
* **`readOnnx`**: Ingests the protobuf buffer, extracts graph inputs/outputs (`valueInfo`), initializers/weights (`initializer`), operator nodes (`node`), and custom domain checks [app/src/gpu/models/onnx.ts:147-166]().
* **Data Types**: Maps ONNX `TensorProto.DataType` enums (FLOAT, INT8, FLOAT16, BFLOAT16, etc.) to element widths and type strings [app/src/gpu/models/onnx.ts:16-20]().

### PyTorch Pickle Loader (`pickle.ts`)
PyTorch checkpoint files (`.pt`, `.pth`, `pytorch`) rely on Python pickle serialization. Eleven statically analyzes pickle byte streams to discover dependencies and safety risks.
* **`pickleImports`**: Scans opcode streams (such as global `c` opcodes and memoized strings) to extract imported Python packages and classes (`collections.OrderedDict`, `torch.Size`) rather than relying on raw data bytes [app/tests/models.test.ts:18-29]().
* **`loadEffect` & Risk Analysis**: Classifies imported symbols by their side effects (`data`, `layer`, `class`, or `runs code`), warning users if a pickle attempts to invoke arbitrary code execution (`builtins.eval`, `posix.system`) [app/tests/models.test.ts:31-49]().

### Safetensors Loader (`safetensors.ts`)
Parses the JSON header specifying tensor names, dtypes, and byte offsets, followed by a memory-mapped binary weights blob [app/tests/models.test.ts:66-70]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model File Ingestion"]
        B["Binary Format Identification"]
        C["Security Risk Evaluation"]
    end

    subgraph "Code Entity Space"
        D["readGguf(path)"]:::file
        E["readOnnx(path)"]:::file
        F["readPickle(path)"]:::file
        G["readSafetensors(path)"]:::file
        H["pickleImports(data)"]:::func
        I["loadEffect(name)"]:::func
    end

    A --> D
    A --> E
    A --> F
    A --> G
    B --> D
    B --> E
    F --> H
    H --> I
    I --> C

    classDef file fill:#f9f,stroke:#333,stroke-width:2px;
    classDef func fill:#bbf,stroke:#333,stroke-width:2px;
```

> **Sources**: `app/src/gpu/models/onnx.ts` [app/src/gpu/models/onnx.ts:1-198](), `app/tests/models.test.ts` [app/tests/models.test.ts:1-138]()

---

## 2. Facts Extraction, Risk Analysis & Tensor Grouping

Once a model is parsed into the generic `ModelInfo` type [app/src/gpu/types.ts:59-74](), the facts extraction pipeline (`facts.ts`) processes the internal structures to power the UI and agent context.

### Key Data Structures and Functions
* **`pagesOf(model)`**: Computes active pages for the model view based on available contents: `overview`, `tensors`, `nodes`, `metadata`, `template`, and `loads` [app/src/gpu/models/facts.ts:17-26]().
* **`tensorGroups(tensors)`**: Aggregates raw tensors into semantic layers and blocks (e.g., `blk.0`, `Embeddings`, `Output`) by matching naming conventions like `blk.<number>.*` or `model.layers.<number>.*` [app/tests/models.test.ts:85-92]().
* **`tensorRole(name)`**: Maps tensor suffixes (like `attn_q.weight`, `down_proj.weight`) to descriptive human-readable roles [app/tests/models.test.ts:90-92]().
* **`ModelRisk`**: Captures security warnings, system prompts (`systemPrompt`), untrusted templates (`template`), foreign operations (`foreignOps`), and code execution hazards (`runs code`) [app/src/gpu/types.ts:35-42]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        J["Model Metadata & Facts"]
        K["Tensor Block Grouping"]
    end

    subgraph "Code Entity Space"
        L["pagesOf(model)"]:::func
        M["ggufFacts(model)"]:::func
        N["safetensorsFacts(model)"]:::func
        O["tensorGroups(tensors)"]:::func
        P["tensorRole(name)"]:::func
    end

    J --> L
    J --> M
    J --> N
    K --> O
    O --> P

    classDef func fill:#bbf,stroke:#333,stroke-width:2px;
```

> **Sources**: `app/src/gpu/models/facts.ts` [app/src/gpu/models/facts.ts:1-300](), `app/src/gpu/types.ts` [app/src/gpu/types.ts:23-74]()

---

## 3. Model View, Sidebar & Workbench Integration

Model analysis results are rendered within the GPUI workbench shell, substituting standard binary disassembly panes with model-specific inspectors.

### Core UI Components
* **`ModelView`**: Renders the active model page (`overview`, `tensors`, `nodes`, `metadata`, `template`, `loads`) [app/src/workbench/GpuTabs.tsx:56-69]().
* **`ModelSections`**: Sidebar sections for model workspaces:
  * `InThisModel`: Lists available navigation pages with entry counts [app/src/workbench/sidebar/ModelSections.tsx:39-51]().
  * `Blocks`: Hierarchical tree grouping tensors by transformer blocks or module scopes [app/src/workbench/sidebar/ModelSections.tsx:54-83]().
* **`ModelTab`**: Connects workbench tab state to model data lookup and tensor inspector navigation [app/src/workbench/GpuTabs.tsx:56-69]().
* **`ModelStatus` / `ModelStatus` Bar**: Replaces code disassembly status with header read counters and format summaries [app/src/workbench/StatusBar.tsx:21-36]().
* **`EmptyModelChat`**: Provides model-specific prompt suggestions (`workbench.view.agent.model.contents`, `template`, `quantized`, `io`, `imports`) for the agent panel [app/src/workbench/AgentPanel.tsx:41-75]().

> **Sources**: `app/src/workbench/sidebar/ModelSections.tsx` [app/src/workbench/sidebar/ModelSections.tsx:1-83](), `app/src/workbench/GpuTabs.tsx` [app/src/workbench/GpuTabs.tsx:56-69](), `app/src/workbench/StatusBar.tsx` [app/src/workbench/StatusBar.tsx:21-36](), `app/src/workbench/AgentPanel.tsx` [app/src/workbench/AgentPanel.tsx:41-75]()

---

## 4. Verification & Unit Testing

Model format loaders and analysis passes are rigorously verified through automated test suites in `app/tests/models.test.ts`. These tests validate edge cases in pickle deserialization, GGUF tensor mixing sums, ONNX protobuf field extraction, and risk prompt detection.

> **Sources**: `app/tests/models.test.ts` [app/tests/models.test.ts:1-138]()

---

# Page: Home, Projects & Settings

# Home, Projects & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/chat/Conversation.tsx](app/src/chat/Conversation.tsx)
- [app/src/chat/threadMenu.ts](app/src/chat/threadMenu.ts)
- [app/src/engine/binaryInfo.ts](app/src/engine/binaryInfo.ts)
- [app/src/home/AgentActivity.tsx](app/src/home/AgentActivity.tsx)
- [app/src/home/Canvas.tsx](app/src/home/Canvas.tsx)
- [app/src/home/Landing.tsx](app/src/home/Landing.tsx)
- [app/src/home/WhatsNew.tsx](app/src/home/WhatsNew.tsx)
- [app/src/settings/catalog.ts](app/src/settings/catalog.ts)
- [app/src/settings/store.ts](app/src/settings/store.ts)
- [app/tests/rea-objc.test.ts](app/tests/rea-objc.test.ts)

</details>



## Purpose and Scope
This page provides a high-level overview of Eleven's non-workbench surfaces: the landing page, home screen components, project management, command palette, and the Zod-backed settings and configuration subsystem. 

As a parent page, it summarizes the architecture of these non-workbench modules and links to detailed child pages for deeper technical walkthroughs.

---

## 6.1 Home Screen & What's New

The home experience greets users with a landing interface (`Landing`) [app/src/home/Landing.tsx:45-61] featuring a centralized chat composer, quick starter suggestions for binaries, shaders, and models, and an integrated preview canvas (`Canvas`) [app/src/home/Canvas.tsx:57-101] that surfaces decompiled functions or tool outputs inline. 

The sidebar and landing integration incorporates real-time agent activity tracking via `AgentActivity` [app/src/home/AgentActivity.tsx:56-82], highlighting ongoing tasks and proposed edits from active ACP sessions. Additionally, release notes and feature announcements are displayed using the `WhatsNew` component [app/src/home/WhatsNew.tsx:103-141], rendering aside-style cards complete with release art and interactive paginators.

```mermaid
graph TD
    LandingScreen["Landing"] -->|embeds| Composer["Composer Component"]
    LandingScreen -->|renders| Suggestions["Suggestion Cards"]
    HomeShell["Home Shell"] -->|hosts| Canvas["Canvas Component"]
    HomeShell -->|tracks| AgentAct["AgentActivity"]
    HomeShell -->|displays| WhatsNew["WhatsNew Announcement Card"]
    
    subgraph "Code Entity Space"
        LandingScreen --> FileLanding["app/src/home/Landing.tsx:45"]
        Canvas --> FileCanvas["app/src/home/Canvas.tsx:57"]
        AgentAct --> FileAgentActivity["app/src/home/AgentActivity.tsx:56"]
        WhatsNew --> FileWhatsNew["app/src/home/WhatsNew.tsx:103"]
    end
```
*Diagram 1: Natural Language to Code Entity Space mapping for Home UI components.*

**Sources:**
- `app/src/home/Landing.tsx:45-61`
- `app/src/home/Canvas.tsx:57-101`
- `app/src/home/AgentActivity.tsx:56-82`
- `app/src/home/WhatsNew.tsx:103-141`

For detailed breakdowns of the landing canvas layout, sidebar integrations, and news feed logic, see [Home Screen & What's New](#6.1).

---

## 6.2 Projects & Palette

Projects manage target binaries, discovered architectural slices [app/src/engine/binaryInfo.ts:5-10], project persistence, and associated workspace files. The projects page handles listing recent targets, categorizing file types with distinct file icons, and invoking the command and file palette for fast navigation.

**Sources:**
- `app/src/engine/binaryInfo.ts:5-10`

For full technical specifications on project file structures, project loading procedures, and palette indexing, see [Projects & Palette](#6.2).

---

## 6.3 Settings System

Eleven's configuration infrastructure is built around a strongly-typed Zod-backed settings store [app/src/settings/store.ts:1-165] that defines global defaults, permissions, appearance tokens, editor behavior, tool paths (`PATH_KEYS`), and toolchain preferences.

Settings screens and controls are dynamically constructed via catalog definitions [app/src/settings/catalog.ts:29-127]. The context type `Ctx` exposes stateupdaters, toasts, probes, and reset actions that allow settings sections to safely modify store values and trigger side effects such as toolchain adoption [app/src/settings/catalog.ts:110] or folder clearance [app/src/settings/catalog.ts:18].

```mermaid
graph TD
    UserSettings["Settings Store"] -->|validates via| ZodSchema["Zod Schema Definitions"]
    UserSettings -->|provides state to| Catalog["catalog.ts Ctx"]
    Catalog -->|builds rows via| Helpers["makeHelpers tg/seg/sel/path"]
    Helpers -->|invokes updates| StoreSave["saveSettings / Store"]

    subgraph "Code Entity Space"
        UserSettings --> FileStore["app/src/settings/store.ts:52"]
        Catalog --> FileCatalog["app/src/settings/catalog.ts:29"]
        Helpers --> FileHelpers["app/src/settings/catalog.ts:87"]
    end
```
*Diagram 2: Settings Data Flow mapping from store definitions to catalog helpers.*

**Sources:**
- `app/src/settings/store.ts:1-165`
- `app/src/settings/catalog.ts:29-127`

For complete details on the settings store schema, catalog pages, and system probes, see [Settings System](#6.3).

---

## 6.4 Keybindings, Menus & Notifications

Navigation across non-workbench and workbench surfaces relies on a centralized command registry, customizable keymaps (`KEYMAP_IDS`), menu bar definitions (`useMenuBar`), and notification systems (including moments, toasts, and completion alerts configured in `Settings`).

**Sources:**
- `app/src/settings/store.ts:8-9`

For details on command registration, keyboard shortcut overrides, and notification dispatchers, see [Keybindings, Menus & Notifications](#6.4).

---

# Page: Home Screen & What's New

# Home Screen & What's New

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/news/ask.png](app/assets/news/ask.png)
- [app/assets/news/glass.png](app/assets/news/glass.png)
- [app/scripts/news-shots.tsx](app/scripts/news-shots.tsx)
- [app/src/chat/Conversation.tsx](app/src/chat/Conversation.tsx)
- [app/src/chat/threadMenu.ts](app/src/chat/threadMenu.ts)
- [app/src/home/AgentActivity.tsx](app/src/home/AgentActivity.tsx)
- [app/src/home/Canvas.tsx](app/src/home/Canvas.tsx)
- [app/src/home/Home.tsx](app/src/home/Home.tsx)
- [app/src/home/Landing.tsx](app/src/home/Landing.tsx)
- [app/src/home/Sidebar.tsx](app/src/home/Sidebar.tsx)
- [app/src/home/WhatsNew.tsx](app/src/home/WhatsNew.tsx)
- [app/src/home/news.ts](app/src/home/news.ts)
- [app/src/settings/Nav.tsx](app/src/settings/Nav.tsx)
- [app/src/workbench/Nav.tsx](app/src/workbench/Nav.tsx)
- [app/tests/scrollbars.test.ts](app/tests/scrollbars.test.ts)
- [app/tests/whats-new.test.tsx](app/tests/whats-new.test.tsx)

</details>



## Purpose and Scope
This page details the implementation of the home screen surfaces in Eleven (`https://github.com/Zfinix/eleven`), covering the landing interface [app/src/home/Landing.tsx](), the sliding code preview canvas [app/src/home/Canvas.tsx](), the home sidebar with project history and agent activity [app/src/home/Sidebar.tsx](), [app/src/home/AgentActivity.tsx](), and the "What's New" release notes feed subsystem [app/src/home/WhatsNew.tsx](), [app/src/home/news.ts]().

---

## 6.1.1 Landing Interface & Canvas Code View

When launched without an active project or upon resetting state, the application renders the `Landing` screen [app/src/home/Landing.tsx:45] which presents the application icon [app/src/home/Landing.tsx:49], the central command composer, and dynamic suggestion cards categorized by target type (`Binary`, `Model`, `App`, `Shader`) [app/src/home/Landing.tsx:9-23]. Clicking a suggestion populates the chat composer with the prompt variant `ask` [app/src/home/Landing.tsx:34].

When an agent inspects or reads a function during a conversation, the application slides in the `Canvas` panel [app/src/home/Canvas.tsx:57]. The canvas features a tabbed navigation bar supporting multiple code or tool result views [app/src/home/Canvas.tsx:12-20], breadcrumbs detailing architecture and target names [app/src/home/Canvas.tsx:85-95], and a syntax-highlighted code rendering surface backed by `CodeView` [app/src/home/Canvas.tsx:31].

```mermaid
graph TD
    User["User Interaction"] -->|Clicks Suggestion| Landing["Landing.tsx:Landing"]
    Landing -->|Initializes Prompt| Chat["Chat Thread State"]
    Agent["ACP Agent"] -->|Reads Procedure| Canvas["Canvas.tsx:Canvas"]
    Canvas -->|Loads Tabs| CodeBody["Canvas.tsx:CodeBody"]
    CodeBody -->|Renders Listing| CodeView["components/code/CodeView"]
```
*Sources: [app/src/home/Landing.tsx:45-61](), [app/src/home/Canvas.tsx:57-101]()*

---

## 6.1.2 Home Sidebar & Agent Activity

The home sidebar (`Sidebar`) manages project history, recent chat threads, app appearance switching (`Dark`, `Light`, `System`) [app/src/home/Sidebar.tsx:16,126], and persistent quick actions [app/src/home/Sidebar.tsx:60]. Project rows calculate relative time elapsed using `ago()` and list associated chat counts [app/src/home/Sidebar.tsx:48-54].

Concurrently, `AgentActivity` inspects the current project's edit log via `loadProject` [app/src/home/AgentActivity.tsx:13-20] to display active background tasks, ongoing tool executions, and recent agent-proposed or applied modifications (`Edit`) directly inside the sidebar [app/src/home/AgentActivity.tsx:56-82].

```mermaid
graph TD
    Sidebar["Sidebar.tsx:Sidebar"] -->|Reads Projects| ProjectRow["Sidebar.tsx:ProjectRow"]
    Sidebar -->|Reads Chat Summaries| ChatRow["Sidebar.tsx:ChatRow"]
    Sidebar -->|Monitors Project Edits| AgentActivity["AgentActivity.tsx:AgentActivity"]
    AgentActivity -->|Calls loadProject| ProjectStore["engine/project.ts:loadProject"]
    AgentActivity -->|Renders Edits| ActivityRow["AgentActivity.tsx:ActivityRow"]
```
*Sources: [app/src/home/Sidebar.tsx:48-124](), [app/src/home/AgentActivity.tsx:13-82]()*

---

## 6.1.3 What's New Feed & Release Notes Subsystem

The "What's New" subsystem surfaces feature announcements and release highlights as floating dialog cards over the interface [app/src/home/WhatsNew.tsx:103]. 

- **Data Definition**: News items are defined statically in `NEWS` [app/src/home/news.ts:28] with fields for `id`, localizable `title` and `body` keys, `NewsArt` assets (either icon groups or screenshots) [app/src/home/news.ts:10-12], and `NewsAction` triggers (such as navigating to a Settings page) [app/src/home/news.ts:15-17].
- **Persistence**: Dismissed news identifiers are stored persistently via `supportPath("news.json")` [app/src/home/news.ts:91,103]. `isNewsDismissed(id)` checks local persistence files to suppress already-seen cards [app/src/home/news.ts:99-101].

```mermaid
graph TD
    NewsData["news.ts:NEWS"] -->|Feeds Array| WhatsNew["WhatsNew.tsx:WhatsNew"]
    WhatsNew -->|Renders Hero Art| Hero["WhatsNew.tsx:Hero"]
    WhatsNew -->|Triggers Action| Action["news.ts:NewsAction"]
    Action -->|Opens Settings| Settings["settings/open.ts:openSettings"]
    WhatsNew -->|Dismisses Card| Dismiss["news.ts:dismissNews"]
    Dismiss -->|Writes JSON| Storage["lib/support.ts:supportPath"]
```
*Sources: [app/src/home/WhatsNew.tsx:103-141](), [app/src/home/news.ts:28-111]()*

---

# Page: Projects & Palette

# Projects & Palette

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/formats/amd.svg](app/assets/formats/amd.svg)
- [app/assets/formats/android.svg](app/assets/formats/android.svg)
- [app/assets/formats/huggingface.svg](app/assets/formats/huggingface.svg)
- [app/assets/formats/llama-cpp.svg](app/assets/formats/llama-cpp.svg)
- [app/assets/formats/nvidia.svg](app/assets/formats/nvidia.svg)
- [app/assets/formats/onnx.svg](app/assets/formats/onnx.svg)
- [app/assets/formats/pytorch.svg](app/assets/formats/pytorch.svg)
- [app/assets/formats/tensorflow.svg](app/assets/formats/tensorflow.svg)
- [app/assets/formats/vulkan.svg](app/assets/formats/vulkan.svg)
- [app/src/components/FileIcon.tsx](app/src/components/FileIcon.tsx)
- [app/src/keys/keymaps.ts](app/src/keys/keymaps.ts)
- [app/src/keys/tools.ts](app/src/keys/tools.ts)
- [app/src/lib/fileIcon.ts](app/src/lib/fileIcon.ts)
- [app/src/projects/ProjectsPage.tsx](app/src/projects/ProjectsPage.tsx)
- [app/src/workbench/Lists.tsx](app/src/workbench/Lists.tsx)
- [app/src/workbench/Palette.tsx](app/src/workbench/Palette.tsx)
- [app/src/workbench/sidebar/Top.tsx](app/src/workbench/sidebar/Top.tsx)

</details>



## Purpose and Scope
This page covers the non-workbench project management interfaces, the command/action palette, project switching mechanisms, file icon rendering pipelines, and keymap configuration systems. Specifically, it details how user projects (`.eleven` documents and binary targets) are rendered and managed via `ProjectsPage.tsx`, how quick actions and navigation occur through `Palette.tsx`, how sidebar project switching works in `Top.tsx`, how file format icons are extracted and cached in `fileIcon.ts`, and how multi-tool keybindings are managed in `keymaps.ts` and `tools.ts`.

Sources: `app/src/projects/ProjectsPage.tsx:1-135()`, `app/src/workbench/Palette.tsx:1-100()`, `app/src/workbench/sidebar/Top.tsx:1-98()`, `app/src/lib/fileIcon.ts:1-90()`, `app/src/keys/keymaps.ts:1-149()`

---

## Projects Management & UI (`ProjectsPage.tsx`)

The `ProjectsPage` component (`[app/src/projects/ProjectsPage.tsx:1-210]`) serves as the dashboard where users inspect, open, rename, duplicate, forget, or delete past reverse-engineering projects. 

### Key Data Structures and Functions
- **`ProjectEntry`**: Metadata record tracking project identifiers, display names, kinds (`app`, `binary`, `gpu`, `model`), target architectures (`arch`), original file paths, and last opened timestamps (`openedAt`) [[app/src/engine/project.ts:1-10]()].
- **`ProjectCard`**: Renders individual project entries in a responsive grid layout (`CARD_MIN = 220`), showing file icons, status pills, and context menus (`CardMenu`) [[app/src/projects/ProjectsPage.tsx:75-127]()].
- **Document & Project Operations**: Integrates with document management layers to rename (`renameDocument`, `renameProject`), duplicate (`askSavePath`, `copyFileSync`), forget (`forgetProject`), and permanently delete (`deleteDocument`, `deleteProject`) files from disk [[app/src/projects/ProjectsPage.tsx:90-125]()].

```mermaid
graph TD
  A["ProjectsPage"] --> B["ProjectCard"]
  B --> C["ProjectIcon"]
  B --> D["CardMenu"]
  D --> E["renameDocument / renameProject"]
  D --> F["copyFileSync"]
  D --> G["forgetProject / deleteProject"]

  classDef default font-family:monospace;
```
*Figure 1: Project management component hierarchy.*

Sources: `app/src/projects/ProjectsPage.tsx:1-135()`, `app/src/engine/project.ts:1-10()`

---

## The Command & Action Palette (`Palette.tsx`)

The palette is a modal quick-action interface implemented in `[app/src/workbench/Palette.tsx:1-285]` that lets users execute workspace commands, navigate functions, inspect strings, and export code without leaving the keyboard.

### Action Categories and Execution Flow
Actions exposed by `useActions()` are divided into three primary sections (`Section`):
1. **`function`**: Contextual operations on the current function or focus address (e.g., `rename`, `xrefs`, `bookmark`, copy/export pseudocode and assembly, byte patching) [[app/src/workbench/Palette.tsx:49-72]()].
2. **`view`**: Workbench layout modifications (e.g., toggling pseudocode, graphs, string lists, splitting panes, revealing terminals or bottom docks) [[app/src/workbench/Palette.tsx:73-87]()].
3. **`file`**: Project-level operations (e.g., compare views, debuggers, bulk exports, clearing patches, opening settings) [[app/src/workbench/Palette.tsx:88-99]()].

```mermaid
graph TD
  A["UserInvokesPalette (cmd-k)"] --> B["Palette.tsx"]
  B --> C["useActions()"]
  C --> D["Section: function"]
  C --> E["Section: view"]
  C --> F["Section: file"]
  D --> G["runCommand / wb.patch"]
  E --> G
  F --> G

  classDef default font-family:monospace;
```
*Figure 2: Action palette command dispatch flow.*

Sources: `app/src/workbench/Palette.tsx:1-100()`

---

## Project Switching & Sidebar Integration (`Top.tsx`)

The workbench sidebar provides quick project switching capabilities via `ProjectSwitcher` and `ProjectRows` in `[app/src/workbench/sidebar/Top.tsx:1-98]`.

### Implementation Details
- **`ProjectSwitcher`**: Renders the active project's file glyph, architecture pills, and format labels inside the sidebar header, offering a popover menu of recent projects [[app/src/workbench/sidebar/Top.tsx:60-96]()].
- **`useOpenProject`**: Custom hook that handles opening recent project entries via `chat.openProject(entry)` and updating workbench targets [[app/src/workbench/sidebar/Top.tsx:27-33]()].
- **`ProjectRows`**: Maps over available projects in chat history, utilizing `SideRow` elements with native file icons [[app/src/workbench/sidebar/Top.tsx:41-52]()].

Sources: `app/src/workbench/sidebar/Top.tsx:1-98()`

---

## File Icons, Format Logos & Visual Assets (`fileIcon.ts`)

Eleven renders native file icons, application badges, and format-specific vector logos through `[app/src/lib/fileIcon.ts:1-90]`.

### Icon Resolution Strategy
1. **Format Logos (`LOGOS`)**: Matches file extensions (e.g., `.apk`, `.gguf`, `.onnx`, `.cuda`, `.spv`) to specialized vector graphics (Android, CUDA, ROCm, SPIR-V, GGUF, ONNX, PyTorch) stored in `app/assets/formats/` [[app/src/lib/fileIcon.ts:25-36](), [app/assets/formats/android.svg:1]()].
2. **Native Extraction (`fileIcon`)**: On macOS, uses `NSWorkspace` object scripts or `sips` utilities to capture high-resolution application and binary icons, caching resulting PNG hashes under `cacheRoot()/icons` [[app/src/lib/fileIcon.ts:8-20](), [app/src/lib/fileIcon.ts:64-89]()].

```mermaid
graph TD
  A["fileIcon(source)"] --> B{"Is Known Format Logo?"}
  B -->|Yes| C["formatLogo() -> SVG/Color Source"]
  B -->|No| D{"Platform === mac?"}
  D -->|Yes| E["NSWorkspace / sips Render"]
  E --> F["Cached PNG Hash"]
  D -->|No| G["Fallback Icon"]

  classDef default font-family:monospace;
```
*Figure 3: File icon and format logo resolution pipeline.*

Sources: `app/src/lib/fileIcon.ts:1-90()`, `app/assets/formats/android.svg:1-2()`

---

## Keymaps, Keybindings & Tool Shortcuts (`keymaps.ts`, `tools.ts`)

Eleven supports customizable keymaps modeled after popular reverse-engineering tools and code editors (`hopper`, `ida`, `ghidra`, `binja`, `vscode`, `zed`, `xcode`) [[app/src/keys/keymaps.ts:7-16](), [app/src/keys/keymaps.ts:67-76]()].

### Keymap Configuration & Tool Discovery
- **`Combo` Representation**: Modifiers follow Apple's ordering convention (e.g., `shift-cmd-p`, `space`, `alt-enter`) [[app/src/keys/keymaps.ts:4-5](), [app/src/keys/keymaps.ts:18-65]()].
- **`findTools()`**: Scans local application directories (`/Applications`, `~/Applications`) and environment paths (`GHIDRA_INSTALL_DIR`) to automatically detect installed reverse-engineering suites and ingest their shortcut mappings [[app/src/keys/tools.ts:10-64]()].

Sources: `app/src/keys/keymaps.ts:1-149()`, `app/src/keys/tools.ts:1-64()`

---

# Page: Settings System

# Settings System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [app/src/agents/notify.ts](app/src/agents/notify.ts)
- [app/src/engine/binaryInfo.ts](app/src/engine/binaryInfo.ts)
- [app/src/keys/commands.ts](app/src/keys/commands.ts)
- [app/src/keys/menuActions.ts](app/src/keys/menuActions.ts)
- [app/src/lib/native.ts](app/src/lib/native.ts)
- [app/src/lib/shortcuts.ts](app/src/lib/shortcuts.ts)
- [app/src/notify/notify.ts](app/src/notify/notify.ts)
- [app/src/settings/KeyboardSection.tsx](app/src/settings/KeyboardSection.tsx)
- [app/src/settings/SettingsScreen.tsx](app/src/settings/SettingsScreen.tsx)
- [app/src/settings/catalog.ts](app/src/settings/catalog.ts)
- [app/src/settings/controls.tsx](app/src/settings/controls.tsx)
- [app/src/settings/extras.tsx](app/src/settings/extras.tsx)
- [app/src/settings/info.ts](app/src/settings/info.ts)
- [app/src/settings/pages.ts](app/src/settings/pages.ts)
- [app/src/settings/store.ts](app/src/settings/store.ts)
- [app/src/settings/system.ts](app/src/settings/system.ts)
- [app/tests/rea-objc.test.ts](app/tests/rea-objc.test.ts)

</details>



## Purpose and Scope

The Settings System provides a unified, Zod-backed persistent configuration store, dynamic catalog and page rendering engine [app/src/settings/catalog.ts](), interactive UI controls [app/src/settings/controls.tsx](), real-time visual previews [app/src/settings/extras.tsx](), and asynchronous system/toolchain environment probes [app/src/settings/info.ts](). It enables users to customize Eleven's appearance, editor behavior, binary analysis tools, AI agent permissions, keybindings, and storage paths.

---

## 1. Data Schema & Persistence Store

Settings are defined strongly via TypeScript types and serialized to a JSON file located in the platform's support directory (`SETTINGS_FILE`) [app/src/settings/store.ts](). 

The core configuration schema (`Settings`) covers options ranging from UI appearance, font sizing, and language settings to binary disassembler integration paths (`rizinPath`, `ghidraDir`, `reaPath`) and AI agent permission tables (`PermissionTable`) [app/src/settings/store.ts](). React components access and mutate state reactively using `useSyncExternalStore` hooks bound to the store updates.

```mermaid
graph TD
    subcode["Settings Store Code Entity Space"]
    Store["useSettingsStore()"]
    Sync["useSyncExternalStore()"]
    File["SETTINGS_FILE (settings.json)"]
    Defaults["DEFAULT_SETTINGS"]
    
    File -->|"Read/Parse"| Store
    Store -->|"External Store Binding"| Sync
    Defaults -->|"Fallback"| Store
    Store -->|"Write"| File

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 1: Settings Store and Persistence Flow.*

Sources: `[app/src/settings/store.ts:1-165]()`

---

## 2. Catalog, Context, and Page Builders

The settings catalog (`app/src/settings/catalog.ts`) organizes options into structured groups and pages. It defines a context (`Ctx`) that bundles settings state, update dispatchers, agent lists, system info, and action handlers (such as toast notifications, engine checks, and cache clearing) [app/src/settings/catalog.ts]().

Helper functions simplify row generation:
- `tg`: Boolean toggle fields [app/src/settings/catalog.ts]().
- `seg`: Segmented choice selectors [app/src/settings/catalog.ts]().
- `sel`: Dropdown select menus [app/src/settings/catalog.ts]().
- `path`: File or directory path pickers with file manager reveal handlers [app/src/settings/catalog.ts]().
- `danger`: Destructive operations requiring confirmation dialogs [app/src/settings/catalog.ts]().

```mermaid
graph TD
    subgraph CatalogSpace ["Catalog & Context Flow"]
        CtxObj["Ctx Object"] --> MakeHelpers["makeHelpers(c)"]
        MakeHelpers --> Toggle["tg() (Boolean Toggle)"]
        MakeHelpers --> Seg["seg() (Segmented Control)"]
        MakeHelpers --> Select["sel() (Dropdown Select)"]
        MakeHelpers --> Path["path() (Path Picker)"]
        MakeHelpers --> Danger["danger() (Destructive Action)"]
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 2: Catalog Helper Factories.*

Sources: `[app/src/settings/catalog.ts:1-136]()`

---

## 3. Settings Screen & Navigation

`SettingsScreen` provides the main multi-page settings layout, incorporating a sidebar navigation component (`Nav`), live search indexing across setting rows, confirmation modals, and toast alerts (`SettingsToast`) [app/src/settings/SettingsScreen.tsx]().

It also performs automated background checks for application updates (`checkAppUpdate()`) and external analysis engines (Rizin and Ghidra version validation) [app/src/settings/SettingsScreen.tsx]().

```mermaid
graph TD
    subgraph ScreenSpace ["SettingsScreen Execution"]
        Init["SettingsScreen(initial, onBack, onSetup)"] --> StoreHook["useSettings()"]
        StoreHook --> BuildPages["buildPages(ctx)"]
        BuildPages --> Filter["Row Search & Filtering"]
        Filter --> RenderUI["Render GroupView & Previews"]
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 3: SettingsScreen Rendering Pipeline.*

Sources: `[app/src/settings/SettingsScreen.tsx:1-150]()`

---

## 4. Controls & Visual Previews

The settings interface uses a set of primitive UI controls (`Toggle`, `Segmented`, `Select`, `Range`) defined in `controls.tsx` [app/src/settings/controls.tsx]() and dynamic live previews in `extras.tsx` [app/src/settings/extras.tsx]().

Previews include:
- `CodePreview`: Renders sample code block lines with syntax highlighting adjusted for active color schemes, font sizes, and line numbers [app/src/settings/extras.tsx]().
- `AddressPreview`: Formats hexadecimal instruction addresses according to address prefix/padding preferences [app/src/settings/extras.tsx]().
- `WindowPreview`: Simulates desktop transparency and frost blur parameters using GPUI linear gradients and shadow properties [app/src/settings/extras.tsx]().

```mermaid
graph TD
    subgraph PreviewSpace ["Preview Rendering Components"]
    SettingsState["Settings State"] --> CodePrev["CodePreview"]
    SettingsState --> AddrPrev["AddressPreview"]
    SettingsState --> WinPrev["WindowPreview"]
    CodePrev --> SyntaxHighlight["syntaxFor(scheme, palette)"]
    WinPrev --> GlassEffect["onGlass(palette, transparency)"]
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 4: Real-time Preview Architecture.*

Sources: `[app/src/settings/extras.tsx:1-128](), [app/src/settings/controls.tsx:1-128]()`

---

## 5. System Information Probes & Toolchain Checks

The info subsystem (`app/src/settings/info.ts`) probes the host operating system to locate critical binaries, Java runtimes, disassembler toolchains, and measure data storage footprints [app/src/settings/info.ts]().

Key probes include:
- Binary analysis backends (`rizin`, `ghidra`, `hopper`, `ida`) [app/src/settings/info.ts]().
- REA protocol daemon detection (`reaProgram`) [app/src/settings/info.ts]().
- Local cache, project, and recording directory size aggregation [app/src/settings/info.ts]().
- Release channel fetching via GitHub API integrations [app/src/settings/info.ts]().

```mermaid
graph TD
    subgraph ProbeSpace ["System Probe Entity Space"]
        Gather["gather()"] --> Rizin["Rizin Version Check"]
        Gather --> Ghidra["Ghidra Directory Validation"]
        Gather --> Java["JAVA_HOME Probe"]
        Gather --> Rea["REA Daemon Status"]
        Gather --> Sizes["Storage Footprint Aggregation"]
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 5: Environment and Toolchain Probing Workflow.*

Sources: `[app/src/settings/info.ts:1-174]()`

---

# Page: Keybindings, Menus & Notifications

# Keybindings, Menus & Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/KeymapIcon.tsx](app/src/components/KeymapIcon.tsx)
- [app/src/keys/commands.ts](app/src/keys/commands.ts)
- [app/src/keys/menus.ts](app/src/keys/menus.ts)
- [app/src/notify/moments.ts](app/src/notify/moments.ts)
- [app/src/notify/useChatMoments.ts](app/src/notify/useChatMoments.ts)
- [app/src/settings/KeyboardSection.tsx](app/src/settings/KeyboardSection.tsx)
- [app/src/settings/SettingsScreen.tsx](app/src/settings/SettingsScreen.tsx)
- [app/src/settings/controls.tsx](app/src/settings/controls.tsx)
- [app/src/settings/extras.tsx](app/src/settings/extras.tsx)
- [app/src/settings/info.ts](app/src/settings/info.ts)
- [app/src/settings/pages.ts](app/src/settings/pages.ts)
- [app/tests/menu-bar.test.ts](app/tests/menu-bar.test.ts)
- [app/tests/notify.test.ts](app/tests/notify.test.ts)

</details>



## Purpose and Scope

This page documents the input and notification subsystem of Eleven (`https://github.com/Zfinix/eleven`), which bridges user interactions (keyboard shortcuts and menu bar selections) with the application state and relays background events (such as agent completion or permission prompts) to system desktop notifications. 

The scope covers:
- The centralized commands registry (`app/src/keys/commands.ts`) and keymap mappings (`app/src/keys/keymaps.ts`).
- Menu bar construction, menu contexts, and action routing (`app/src/keys/menus.ts`).
- The keyboard customization UI (`app/src/settings/KeyboardSection.tsx`).
- The notification moment model and chat integration (`app/src/notify/moments.ts`, `app/src/notify/useChatMoments.ts`).

Sources: `app/src/keys/commands.ts`, `app/src/keys/keymaps.ts`, `app/src/keys/menus.ts`, `app/src/settings/KeyboardSection.tsx`, `app/src/notify/moments.ts`, `app/src/notify/useChatMoments.ts`

---

## 1. Commands Registry & Keymap Architecture

Eleven decouples the abstract concept of an application action from its physical keybinding. Every action is registered as a `CommandId` belonging to a `CommandGroup` (`Navigate`, `Annotate`, `View`, `Agent`, `Debugger`) defined in `app/src/keys/commands.ts:3-16`.

```typescript
export const COMMANDS: readonly Command[] = [
  { id: "goto", group: "Navigate" },
  { id: "palette", group: "Navigate" },
  ...
];
``` [app/src/keys/commands.ts:20-67]

Keymaps define how combinations of keys (`Combo`) map to these `CommandId` tokens across different preset styles (e.g., Eleven, Hopper, Ghidra, VS Code, Zed, Xcode) via `app/src/settings/KeyboardSection.tsx:28`.

Diagram: Command and Keymap Resolution Flow
```mermaid
graph TD
  UserKeyPress["User Key Press"] --> KeymapEngine["comboFor(keymapId, combo)"]
  KeymapEngine --> ResolvedCommand["CommandId"]
  ResolvedCommand --> CommandHandler["Command Dispatcher"]
  CommandHandler --> ActionExecution["Execute Action"]
  
  classDef default fill:#none,stroke:#333,stroke-width:1px;
```
Sources: `app/src/keys/commands.ts:3-67`, `app/src/settings/KeyboardSection.tsx:28`

---

## 2. Menu Bar Generation & Menu Actions

The desktop menu bar is constructed dynamically via `menuBar(ctx: MenuContext)` in `app/src/keys/menus.ts:64`. It adapts to the active view state by inspecting what shortcuts are bound and what menu actions are offered.

```typescript
export type MenuContext = {
  readonly combo: (id: CommandId) => Combo;
  readonly bound: (id: CommandId) => boolean;
  readonly offered: (id: MenuActionId) => boolean;
  readonly recent: readonly RecentProject[];
};
``` [app/src/keys/menus.ts:11-16]

When a user selects a menu item, it returns a `MenuChoice` discriminated union:
```typescript
export type MenuChoice =
  | { readonly kind: "command"; readonly id: CommandId }
  | { readonly kind: "action"; readonly id: MenuActionId }
  | { readonly kind: "recent"; readonly id: string }
  | { readonly kind: "app"; readonly id: AppItem };
``` [app/src/keys/menus.ts:24-28]

Diagram: Menu Selection to Action Routing
```mermaid
graph TD
  UserClick["User Menu Selection"] --> MenuChoiceEval["choiceId(choice)"]
  MenuChoiceEval --> ChoiceSwitch{Choice Kind}
  ChoiceSwitch -->|"command"| ExecCommand["Dispatch CommandId"]
  ChoiceSwitch -->|"action"| ExecAction["Dispatch MenuActionId"]
  ChoiceSwitch -->|"recent"| OpenRecent["Open RecentProject id"]
  ChoiceSwitch -->|"app"| AppModal["Launch AppItem handler"]

  classDef default fill:#none,stroke:#333,stroke-width:1px;
```
Sources: `app/src/keys/menus.ts:11-32`, `app/src/keys/menus.ts:64-201`

---

## 3. Keyboard Settings & Shortcut Customization

The settings interface for keyboard shortcuts is managed by `KeyboardSection.tsx` (`app/src/settings/KeyboardSection.tsx:83`). It renders individual shortcut rows (`ShortcutRow`), detects conflicting key combinations (`Clash`), and supports importing shortcuts from external environments (`ImportMenu`).

```typescript
function ShortcutRow({ id, label, combo, changed, recording, clash, first, onRecord, onReset, onCancel, onReplace }: { ... })
``` [app/src/settings/KeyboardSection.tsx:83-95]

When a shortcut clash occurs between two commands, `KeyboardSection` surfaces a warning banner indicating the conflicting combo and the alternate command identifier (`app/src/settings/KeyboardSection.tsx:110-112`).

Sources: `app/src/settings/KeyboardSection.tsx:38-112`

---

## 4. Notifications & Moments Subsystem

Background asynchronous events—such as long-running AI code analysis or permission requests from agent sessions—are converted into user-facing notifications known as `Moment` structures via `app/src/notify/moments.ts:9`.

```typescript
export type Moment =
  | { readonly kind: "agentDone"; readonly chat: ChatRef; readonly agent: string; readonly answer: string }
  | { readonly kind: "agentNeedsYou"; readonly chat: ChatRef; readonly agent: string; readonly ask: number; readonly tool: string; readonly input: unknown; readonly choices: readonly PermissionChoice[] }
  | { readonly kind: "agentStopped"; readonly chat: ChatRef; readonly agent: string; readonly reason: string }
  | { readonly kind: "opened"; readonly project: string; readonly name: string; readonly engine: string; readonly functions: number }
  | { readonly kind: "openFailed"; readonly name: string; readonly advice: string };
``` [app/src/notify/moments.ts:9-14]

The function `noteFor(moment: Moment): Note` transforms a `Moment` into an OS-compatible notification payload (`Note`) containing tags, titles, cleaned body text, and interactive buttons (e.g. `askButtons`) [app/src/notify/moments.ts:62-88].

```typescript
export function noteFor(moment: Moment): Note {
  switch (moment.kind) {
    case "agentDone": {
      const answer = firstLine(moment.answer);
      return { tag: `done:${moment.chat.id}`, title: chatTitle(moment.chat, moment.agent), body: answer ? `${moment.agent}: ${answer}` : t("notify.finished", { agent: moment.agent }), actions: [] };
    }
    ...
``` [app/src/notify/moments.ts:62-67]

Live chat agent events are intercepted by `useChatMoments`, which observes thread state changes and dispatches notifications via `tell()` when turns end or tool permissions are requested (`app/src/notify/useChatMoments.ts:46`).

Diagram: Chat Event to System Notification Flow
```mermaid
graph TD
  AgentEventStream["AgentEvent (turnEnded / permission)"] --> UseChatMoments["useChatMoments(state, info)"]
  UseChatMoments --> BuildMoment{Event Kind}
  BuildMoment -->|"turnEnded"| MomentDone["Moment: agentDone"]
  BuildMoment -->|"permission"| MomentNeeds["Moment: agentNeedsYou"]
  MomentDone --> NoteFor["noteFor(moment)"]
  MomentNeeds --> NoteFor
  NoteFor --> SystemTell["tell(note, options)"]

  classDef default fill:#none,stroke:#333,stroke-width:1px;
```
Sources: `app/src/notify/moments.ts:9-88`, `app/src/notify/useChatMoments.ts:46-86`, `app/tests/notify.test.ts:7-51`

---

# Page: UI Foundations & Internationalization

# UI Foundations & Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/locales/zh.json](app/locales/zh.json)
- [app/src/Shell.tsx](app/src/Shell.tsx)
- [app/src/i18n/en.ts](app/src/i18n/en.ts)
- [app/src/settings/model.ts](app/src/settings/model.ts)
- [app/src/theme.tsx](app/src/theme.tsx)
- [app/src/workbench/DiffView.tsx](app/src/workbench/DiffView.tsx)
- [app/src/workbench/diff.ts](app/src/workbench/diff.ts)
- [app/tests/i18n.test.ts](app/tests/i18n.test.ts)
- [app/tests/m8-diff.test.ts](app/tests/m8-diff.test.ts)
- [app/tests/settings-appearance.test.tsx](app/tests/settings-appearance.test.tsx)

</details>



This parent page outlines the shared design system, theme architecture, window management shell, and the internationalization (i18n) infrastructure utilized across Eleven. 

For detailed technical breakdowns of UI primitives, widget kits, icon assets, and localization validation pipelines, refer to the following child pages:
- For component primitives and theme tokens, see [Component Kit & Theming](#7.1).
- For translation dictionaries, schema enforcement, and fallback mechanics, see [Internationalization (i18n)](#7.2).

---

## 1. Design System & Theme Architecture

Eleven implements a reactive theming model built on GPUIX, supporting dark, light, and system-inherited appearances [app/src/theme.tsx:15-157](). The design system manages color palettes (`DARK` and `LIGHT`), dynamic transparency adjustments (`glassTint`), and backdrop blur radii (`frostRadius`) [app/src/theme.tsx:17-139](). 

The `ThemeContext` React context provider distributes the active palette and appearance mode down the component tree [app/src/theme.tsx:159-165](). The top-level `Shell` container wraps every screen, applying the frosted window backdrop, window borders, drop target handlers, and the context menu layer [app/src/Shell.tsx:24-48]().

Title for the Theme and Shell Architecture Diagram:
```mermaid
graph TD
  UserAppearance["UserAppearanceSetting"] --> ThemeResolver["systemIsDark() / paletteFor()"]
  ThemeResolver --> PaletteTokens["DARK & LIGHT Palette Objects"]
  PaletteTokens --> ThemeContext["ThemeContext Provider"]
  ThemeContext --> ShellLayout["Shell Container"]
  ShellLayout --> GlassEffects["glassTint() & frostRadius()"]
```
Sources: `[app/src/theme.tsx:15-157](), [app/src/Shell.tsx:24-48]()`

---

## 2. Localization & Internationalization (i18n)

The internationalization subsystem is schema-driven, using English as the base type definition dictionary (`en.ts`) to validate all localized strings [app/src/i18n/en.ts:1-3](). Translation keys are strictly typed via message ID guards, preventing invalid or prototype-polluting lookups [app/tests/i18n.test.ts:66-75]().

Non-English locales (such as `zh.json`) are loaded asynchronously and verified against the English schema during test execution [app/locales/zh.json:1-174](), [app/tests/i18n.test.ts:24-35](). The i18n harness checks placeholder parity (e.g., `{version}`, `{count}`) between source strings and target translations, provides automatic fallback to English for missing keys, and handles locale-aware list formatting via `listOf` [app/tests/i18n.test.ts:59-64, 87-92]().

Title for the Internationalization System Architecture Diagram:
```mermaid
graph TD
  SourceSchema["en.ts Dictionary Schema"] --> TranslationEngine["translate() / t() Engine"]
  LocaleFiles["zh.json Locale Files"] --> TranslationEngine
  TranslationEngine --> FallbackHandler["Missing Key Fallback"]
  FallbackHandler --> ParameterInjection["Placeholder Interpolation"]
  ParameterInjection --> ValidationSuite["i18n.test.ts Parity Tests"]
```
Sources: `[app/src/i18n/en.ts:1-3](), [app/locales/zh.json:1-174](), [app/tests/i18n.test.ts:24-92]()`

---

# Page: Component Kit & Theming

# Component Kit & Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/formats/amd.svg](app/assets/formats/amd.svg)
- [app/assets/formats/android.svg](app/assets/formats/android.svg)
- [app/assets/formats/huggingface.svg](app/assets/formats/huggingface.svg)
- [app/assets/formats/llama-cpp.svg](app/assets/formats/llama-cpp.svg)
- [app/assets/formats/nvidia.svg](app/assets/formats/nvidia.svg)
- [app/assets/formats/onnx.svg](app/assets/formats/onnx.svg)
- [app/assets/formats/pytorch.svg](app/assets/formats/pytorch.svg)
- [app/assets/formats/tensorflow.svg](app/assets/formats/tensorflow.svg)
- [app/assets/formats/vulkan.svg](app/assets/formats/vulkan.svg)
- [app/assets/icons/lang-csharp.svg](app/assets/icons/lang-csharp.svg)
- [app/assets/icons/lang-python.svg](app/assets/icons/lang-python.svg)
- [app/assets/icons/lang-typescript.svg](app/assets/icons/lang-typescript.svg)
- [app/assets/icons/lang-zig.svg](app/assets/icons/lang-zig.svg)
- [app/src/Shell.tsx](app/src/Shell.tsx)
- [app/src/components/ContextMenu.tsx](app/src/components/ContextMenu.tsx)
- [app/src/components/FileIcon.tsx](app/src/components/FileIcon.tsx)
- [app/src/components/Toast.tsx](app/src/components/Toast.tsx)
- [app/src/components/ui.tsx](app/src/components/ui.tsx)
- [app/src/settings/model.ts](app/src/settings/model.ts)
- [app/src/theme.tsx](app/src/theme.tsx)
- [app/src/workbench/DiffView.tsx](app/src/workbench/DiffView.tsx)
- [app/src/workbench/diff.ts](app/src/workbench/diff.ts)
- [app/tests/m8-diff.test.ts](app/tests/m8-diff.test.ts)
- [app/tests/settings-appearance.test.tsx](app/tests/settings-appearance.test.tsx)

</details>



## Purpose and Scope
This page details the user interface foundations of Eleven, encompassing the design system primitives, theming tokens, glassmorphism transparency mechanics, and auxiliary layout components (`Shell`, `ContextMenu`, `Toast`, and `FileIcon`). It explains how theme tokens translate into GPUIX-compatible structures and how window-level shells manage layout and drop targets.

---

## 1. Theme Tokens, Appearance & Glass Transparency (`theme.tsx`)

Eleven's visual styling is managed through a centralized token system defined in `app/src/theme.tsx`. The system supports `Dark`, `Light`, and OS-level `System` appearance modes via `Appearance` types and `paletteFor()` [app/src/theme.tsx:15-157]().

### Palettes and Colors
Colors are structured into two static palettes (`DARK` and `LIGHT`) that supply semantic keys (`win`, `card`, `deep`, `fill`, `sel`, `text`, `primary`, `link`, keyword/syntax highlighting colors, etc.) [app/src/theme.tsx:17-109]().

```mermaid
graph TD
  A["AppearanceSettings"] --> B["paletteFor"]
  B --> C["DARK Palette"]
  B --> D["LIGHT Palette"]
  C --> E["nativeTheme"]
  D --> E
  E --> F["GpuixTheme"]

  subgraph "Code Entities"
    B[paletteFor]
    C[DARK]
    D[LIGHT]
    E[nativeTheme]
  end

  style A fill:none,stroke:none
  style F fill:none,stroke:none
```
*Sources: [app/src/theme.tsx:15-185]()*

### Glass and Transparency Mechanics
Dynamic transparency and glass effects are calculated using `glassTint()`, `frostRadius()`, and `onGlass()` [app/src/theme.tsx:117-139](). 
* `glassTint(p, transparency)` extracts RGB channels from the window background token (`win`) and computes an alpha channel based on a 0–100 transparency scale [app/src/theme.tsx:130-134]().
* `onGlass(p, transparency)` adjusts text opacity and surface fills dynamically depending on how translucent the window background is, ensuring legibility over desktop wallpapers [app/src/theme.tsx:117-125]().
* `nativeTheme(p, look, syntax)` maps the palette onto GPUIX's native markdown and code rendering structures (`GpuixTheme`) [app/src/theme.tsx:168-185]().

*Sources: [app/src/theme.tsx:1-185]*

---

##  2. The Shell Container & Layout (`Shell.tsx`)

The `Shell` component (`app/src/Shell.tsx`) acts as the primary layout wrapper for all application screens. It incorporates the frosted window backdrop, the side navigation rail, the main rounded content card (`card`), and the global context menu layer (`ContextMenuLayer`) [app/src/Shell.tsx:20-48]().

### Drop Targets and Context
`Shell` exposes `useDropTarget()` via `DropContext` to allow internal components to capture file drop payloads propagated from the desktop container [app/src/Shell.tsx:12-18](). When `bare` mode is requested, it bypasses rounded card borders for full-window surfaces [app/src/Shell.tsx:24-36]().

```mermaid
graph TD
  A["App.tsx"] --> B["Shell"]
  B --> C["DropContext.Provider"]
  B --> D["Sidebar (side)"]
  B --> E["Content Card"]
  B --> F["ContextMenuLayer"]

  subgraph "Code Entities"
    B[Shell]
    C[DropContext]
    D[useDropTarget]
    F[ContextMenuLayer]
  end

  style A fill:none,stroke:none
```
*Sources: [app/src/Shell.tsx:1-48]()*

---

## 3. Context Menus & Submenus (`ContextMenu.tsx`)

The context menu system (`app/src/components/ContextMenu.tsx`) provides right-click and keyboard-driven contextual menus with support for nesting, icons, shortcuts, and disabled states.

### Core Structures and Flow
* **`MenuAction` & `MenuSubmenu`**: Define actionable items, shortcuts (`keys`), custom logos, and dynamic unavailability strings (`unavailable`) [app/src/components/ContextMenu.tsx:10-22]().
* **`openMenu(x, y, entries)` & `closeMenu()`**: Manage global open/closed states via a reactive listener subscription model (`useSyncExternalStore`) [app/src/components/ContextMenu.tsx:32-72]().
* **`menuOn(build, onClick)`**: Generates auxiliary click and right-click event handler bindings for view components [app/src/components/ContextMenu.tsx:82-97]().
* **`tidy` & `groups`**: Clean up redundant or leading/trailing separators in composite menus [app/src/components/ContextMenu.tsx:51-63]().

```mermaid
graph TD
  A["UserRightClick"] --> B["menuOn"]
  B --> C["openMenu"]
  C --> D["ContextMenuLayer"]
  D --> E["List Component"]
  E --> F["Row Component"]
  F -->|Submenu| G["Nested List"]

  subgraph "Code Entities"
    B[menuOn]
    C[openMenu]
    D[ContextMenuLayer]
    E[List]
    F[Row]
  end

  style A fill:none,stroke:none
  style G fill:none,stroke:none
```
*Sources: [app/src/components/ContextMenu.tsx:1-142]()*

---

## 4. UI Primitives, Notifications & File Icons (`ui.tsx`, `Toast.tsx`, `FileIcon.tsx`)

Eleven's component kit relies on shared atomics and asset renderers:
* **`ui.tsx`**: Supplies baseline UI atoms (such as `Icon`, buttons, and layout containers) integrated with theme colors.
* **`Toast.tsx`**: Manages transient notification toasts, stacking moments and error alerts over workbench surfaces.
* **`FileIcon.tsx` & Assets**: Resolves specific format and programming language icons (e.g., C#, Python, TypeScript, Zig, Android, Vulkan, Pytorch) from `app/assets/icons/` and `app/assets/formats/` [app/assets/icons/lang-python.svg:1](), [app/assets/formats/vulkan.svg:1-1]().

```mermaid
graph TD
  A["File or Format"] --> B["FileIcon.tsx"]
  B --> C["Language Icons (lang-*.svg)"]
  B --> D["Format Icons (formats/*.svg)"]
  E["App State"] --> F["Toast.tsx"]
  F --> G["Notification Overlay"]

  subgraph "Code Entities"
    B[FileIcon]
    F[Toast]
  end

  style A fill:none,stroke:none
  style E fill:none,stroke:none
  style G fill:none,stroke:none
```
*Sources: [app/src/components/FileIcon.tsx](), [app/src/components/Toast.tsx](), [app/src/components/ui.tsx]()*

---

# Page: Internationalization (i18n)

# Internationalization (i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_zh.md](README_zh.md)
- [app/locales/zh.json](app/locales/zh.json)
- [app/src/i18n/en.ts](app/src/i18n/en.ts)
- [app/tests/i18n-render.test.tsx](app/tests/i18n-render.test.tsx)
- [app/tests/i18n.test.ts](app/tests/i18n.test.ts)

</details>



## Purpose and Scope
This page details the internationalization (i18n) subsystem of Eleven. The i18n architecture provides strongly-typed UI translations, runtime locale JSON loading, placeholder substitution, list formatting via `listOf()`, fallback mechanisms to English (`en.ts`), and strict parity validation testing to ensure localized strings preserve exact placeholder signatures.

---

## 1. Schema Definition & `en.ts` Dictionary

The source of truth for all translatable strings is `app/src/i18n/en.ts`. This dictionary acts as the application schema. Every valid message identifier (key) must be defined here, and its English string serves as the default fallback and structural definition for all other locales.

```typescript
/** Every interface message in English, the source each locale file in app/locales translates by id. */
export const en = {
  "device.mac": "this Mac",
  "device.computer": "this computer",
  "update.ready": "Eleven {version} is ready to download.",
  // ...
};
```

Sources: `app/src/i18n/en.ts:1-16`

---

## 2. Locale JSON Loading & Parsing

Localized dictionaries (such as `zh.json`) reside in `app/locales/`. These files map message IDs to translated strings. The `parseLocale()` function loads and validates raw JSON objects, protecting against prototype pollution and malformed entries.

```mermaid
graph TD
    JSON["zh.json"] -->|readFileSync| RawData["RawJSON_Object"]
    RawData -->|parseLocale| Sanitizer["isRecord_&_isMessageId"]
    Sanitizer -->|FilterUnsafeKeys| MapBuilder["Map<string, string>"]
    MapBuilder -->|TranslationLookup| Runtime["translate()"]

    subZ["Natural Language Space: zh.json"]
    subC["Code Entity Space: parseLocale()"]
```

```
Sources: app/locales/zh.json:1-10, app/tests/i18n.test.ts:24-34, app/tests/i18n.test.ts:66-75
```

The parsing step explicitly checks message ID validity using `isMessageId()` to reject dangerous prototype keys like `constructor`, `__proto__`, and `toString`.

Sources: `app/tests/i18n.test.ts:24-35`, `app/tests/i18n.test.ts:66-75`

---

## 3. Translation, Resolution & Fallback Mechanisms

The translation pipeline resolves strings through `translate()` and `t()`. If a specific locale lacks a translation for a given message ID, the system falls back gracefully to the English dictionary (`en`). Placeholders delimited by curly braces (e.g., `{version}`, `{query}`, `{count}`) are dynamically interpolated at runtime.

```mermaid
graph TD
    Call["t(id, replacements)"] --> CheckLocale["LookupInCurrentLocale"]
    CheckLocale -->|Found| Interpolate["SubstitutePlaceholders"]
    CheckLocale -->|Missing| FallbackEN["LookupIn_en_Dictionary"]
    FallbackEN --> Interpolate
    Interpolate --> Result["ReturnString"]

    subZ["Natural Language Space: Localized Message"]
    subC["Code Entity Space: t() & translate()"]
```

```
Sources: app/tests/i18n.test.ts:45-64
```

Sources: `app/src/i18n/en.ts:6-16`, `app/tests/i18n.test.ts:45-64`

---

## 4. Pluralization, Lists (`listOf`), and Formatting Rules

List formatting is handled by the `listOf()` helper, which joins arrays of strings according to the active language's grammatical conjunction rules (e.g., English uses "and", whereas Chinese joins items directly or via localized punctuation).

```typescript
expect(listOf(["Rizin"])).toBe("Rizin");
expect(listOf(["Ghidra 12.1", "Java 21"])).toBe("Ghidra 12.1 and Java 21");
setLanguage("zh");
expect(listOf(["Ghidra 12.1", "Java 21"])).toBe("Ghidra 12.1和Java 21");
```

Sources: `app/tests/i18n.test.ts:87-92`

---

## 5. Language Selection, Automatic System Detection & React Integration

Language management supports explicit overrides as well as automatic system detection. 
- `setLanguage()`: Sets the active locale manually.
- `systemLanguage()`: Detects the host environment language.
- `adoptLanguage()`: Manages settings integration, including the `"auto"` setting which maps to system language.
- `useLanguage()`: React hook that subscribes components to language state changes, triggering a re-render across the widget hierarchy when the locale is updated.

Sources: `app/tests/i18n.test.ts:77-85`, `app/tests/i18n-render.test.tsx:15-29`

---

## 6. Parity and Render Testing Framework

Eleven maintains rigorous test suites for internationalization to prevent missing keys, slot mismatches, and rendering regressions.

### Key Parity Tests (`i18n.test.ts`)
1. **Slot Parity**: Validates that every translation in every locale JSON file contains the exact same placeholder slots (extracted via regex `/\{(\w+)\}/g`) as the English reference in `en.ts`.
2. **Schema & Safety**: Assures that unknown IDs, prototype pollution vectors (`__proto__`, `constructor`), and non-string values are stripped out by `parseLocale()`.

Sources: `app/tests/i18n.test.ts:24-35`, `app/tests/i18n.test.ts:66-75`

### Render Tests (`i18n-render.test.tsx`)
Verifies that switching languages at runtime updates rendered UI components correctly (e.g., switching from English to Chinese updates navigation labels, wizards, and prompts).

```typescript
test("i18n render: switching to Chinese redraws the interface's own words", async () => {
  const screen = new Screen().render(<Root />);
  await screen.until(() => screen.text().includes("What should we take apart?"));
  expect(screen.text()).toContain("General");
  setLanguage("zh");
  await screen.until(() => screen.text().includes("今天拆点什么？"));
  expect(screen.text()).toContain("通用");
  setLanguage("en");
});
```

Sources: `app/tests/i18n-render.test.tsx:31-48`

---

# Page: Build, Release & Testing

# Build, Release & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/install-windows.yml](.github/workflows/install-windows.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [app/script/Eleven.ico](app/script/Eleven.ico)
- [app/script/bundle-linux](app/script/bundle-linux)
- [app/script/bundle-macos](app/script/bundle-macos)
- [app/script/bundle-windows](app/script/bundle-windows)
- [app/script/macos-icon/Assets.car](app/script/macos-icon/Assets.car)
- [app/script/macos-icon/Eleven.icns](app/script/macos-icon/Eleven.icns)
- [app/src/App.tsx](app/src/App.tsx)
- [app/src/components/kit.tsx](app/src/components/kit.tsx)
- [app/src/i18n/index.ts](app/src/i18n/index.ts)
- [app/src/keys/useMenuBar.ts](app/src/keys/useMenuBar.ts)
- [app/src/window.tsx](app/src/window.tsx)

</details>



## Purpose and Scope

The **Build, Release & Testing** subsystem governs how Eleven transforms from TypeScript source code into a distributed, production-ready desktop application across macOS, Windows, and Linux. This infrastructure coordinates standalone binary compilation via Bun, native GPUI integration, external analysis engine packaging (REA and Rizin), automated continuous integration pipelines, and component-level test harnesses. 

This page serves as a high-level overview of the build pipelines, release automation, and testing architecture. For comprehensive implementation details, refer to the following child pages:
- [Platform Bundling & Packaging](#8.1) — covers platform-specific packaging scripts (`bundle-macos`, `bundle-windows`, `bundle-linux`), fast compilation paths (`script/fast`), GPUIX compilation, asset bundling, icons, and code signing/notarization.
- [CI, Installers & Updates](#8.2) — covers GitHub Actions workflows (`ci.yml`, `release.yml`, `install-windows.yml`), installation scripts (`install.sh`, `install.ps1`), update checking, and telemetry integration.
- [Test Suite & Harness](#8.3) — covers `bun test` execution layouts, testing harnesses (`harness.tsx`), mock fixtures (`fakeAgent`, `isolate`), milestone tests, and static linting.

---

## 8.1 Platform Bundling & Packaging

Eleven packages its GPUI React frontend and core TypeScript logic by compiling `src/bundled.ts` into a standalone executable using Bun's native compilation engine [app/script/bundle-linux:25, app/script/bundle-macos:11, app/script/bundle-windows:28]. Platform-specific wrapper scripts handle asset inclusion (`assets/`, `skills/`, `locales/`, `vendor/`), native bridge modules (`gpuix-native.node`), embedded Node.js distributions, and portable builds of the Rizin reverse-engineering framework [app/script/bundle-linux:26-30, app/script/bundle-macos:12-16, app/script/bundle-windows:32-36].

On macOS, packaging compiles an `.app` bundle structure with embedded `Info.plist` metadata and file association declarations [app/script/bundle-macos:6-100]. On Linux, scripts produce portable tarballs and AppImages [app/script/bundle-linux:18-19], while Windows builds package zip archives [app/script/bundle-windows:22] and apply Authenticode signatures using Windows SDK tools [app/script/bundle-windows:80-90].

For detailed information on packaging scripts, dependency pruning, and signing pipelines, see [Platform Bundling & Packaging](#8.1).

```mermaid
tocrt
Title: "Eleven Build and Packaging Pipeline"
graph TD
    subcode["Source Code"] --> bun["Bun Compiler (bundled.ts)"]
    bun --> bin["Platform Executable (Eleven / eleven)"]
    
    subres["Resources & Assets"] --> res["Resources Directory"]
    deps["Native Modules (gpuix-native.node)"] --> res
    rea["REA Engine & Node.js Runtime"] --> res
    rizin["Portable Rizin Framework"] --> res
    
    bin --> pkg["Platform Packer"]
    res --> pkg
    
    pkg --> mac["macOS (.app / .zip)"]
    pkg --> win["Windows (Eleven.exe / .zip)"]
    pkg --> lin["Linux (AppImage / .tar.gz)"]
```
Sources: [app/script/bundle-linux:25-30](), [app/script/bundle-macos:11-16](), [app/script/bundle-windows:28-36]()

---

## 8.2 CI, Installers & Updates

Automated continuous integration and release workflows are managed via GitHub Actions [.github/workflows/ci.yml:1, .github/workflows/release.yml:1]. The CI pipeline performs cross-platform typechecking (`tsc`) across Ubuntu and macOS runners to guarantee code safety before merge [.github/workflows/ci.yml:9-32]. The release workflow compiles platform-specific binaries, fetches tagged dependencies like REA and GPUIX, handles macOS code signing and notarization via `notarytool`, and publishes release artifacts [.github/workflows/release.yml:18-168].

Client installation and runtime maintenance are supported by terminal installation scripts (`install.sh`, `install.ps1`) [.|.github/workflows/install-windows.yml:28], automated application update checks, and lightweight telemetry subsystems [app/src/window.tsx:11-20].

For detailed configuration files, workflow steps, and installation logic, see [CI, Installers & Updates](#8.2).

```mermaid
tocrt
Title: "GitHub Actions CI and Release Workflow"
graph TD
    pr["Pull Request / Push"] --> ci["CI Workflow (ci.yml)"]
    ci --> tc["TypeScript Typecheck (tsc)"]
    
    tag["Git Tag (v*)"] --> rel["Release Workflow (release.yml)"]
    rel --> buildMac["macOS Runner (macos-15)"]
    rel --> buildWin["Windows Runner (windows-latest)"]
    rel --> buildLin["Linux Runner (ubuntu-22.04)"]
    
    buildMac --> sign["Code Signing & Notarization"]
    buildWin --> signWin["Authenticode Signing"]
    
    sign --> artifacts["GitHub Release Artifacts"]
    signWin --> artifacts
    buildLin --> artifacts
```
Sources: [.github/workflows/ci.yml:1-31](), [.github/workflows/release.yml:1-168]()

---

## 8.3 Test Suite & Harness

Eleven utilizes Bun's built-in test runner (`bun test`) alongside custom testing harnesses to validate complex UI interactions, state reducers, and agent communication channels. Testing relies on specialized React test renderers (`harness.tsx`) and mock fixtures such as `fakeAgent`, `isolate`, and `processOwner` to simulate external agent processes and analysis states without requiring full manual environment setup.

The test suite spans milestone functional checks, static lint-style verification tests, and performance benchmarks designed to maintain high stability across core engine bridges and workbench views.

For detailed information on writing tests, configuring harnesses, and utilizing test fixtures, see [Test Suite & Harness](#8.3).

```mermaid
tocrt
Title: "Testing and Harness Architecture"
graph TD
    runner["Bun Test Runner (bun test)"] --> harness["React Test Harness (harness.tsx)"]
    
    harness --> fixtures["Test Fixtures"]
    fixtures --> fakeAgent["fakeAgent Fixture"]
    fixtures --> isolate["isolate Fixture"]
    fixtures --> owner["processOwner Fixture"]
    
    runner --> suites["Test Suites"]
    suites --> milestone["Milestone Tests"]
    suites --> staticLint["Static Verification & Lint"]
    suites --> bench["Performance Benches"]
```
Sources: [app/src/App.tsx:96-103]()

---

# Page: Platform Bundling & Packaging

# Platform Bundling & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/package.json](app/package.json)
- [app/script/build-gpuix](app/script/build-gpuix)
- [app/script/bundle-linux](app/script/bundle-linux)
- [app/script/bundle-macos](app/script/bundle-macos)
- [app/script/bundle-windows](app/script/bundle-windows)
- [app/script/fast](app/script/fast)
- [app/script/package](app/script/package)
- [app/src/App.tsx](app/src/App.tsx)
- [app/src/components/kit.tsx](app/src/components/kit.tsx)
- [app/src/i18n/index.ts](app/src/i18n/index.ts)
- [app/src/keys/useMenuBar.ts](app/src/keys/useMenuBar.ts)
- [app/src/window.tsx](app/src/window.tsx)
- [app/src/workbench/lineCells.ts](app/src/workbench/lineCells.ts)
- [app/tests/harness.tsx](app/tests/harness.tsx)
- [app/tests/line-cells.test.ts](app/tests/line-cells.test.ts)
- [app/tests/m8-types-ui.test.tsx](app/tests/m8-types-ui.test.tsx)
- [app/tests/workbench-menus.test.tsx](app/tests/workbench-menus.test.tsx)

</details>



## Purpose & Scope
This page details the build, compilation, bundling, and distribution mechanics of Eleven. It covers the platform-specific packaging scripts (`script/bundle-macos`, `script/bundle-windows`, `script/bundle-linux`), the development speed runner (`script/fast`), native module compilation (`script/build-gpuix`), codesigning and notarization (`script/package`), and asset/vendor packaging for macOS, Windows, and Linux.

Sources: `app/package.json` [app/package.json:5-11]()

---

## 1. Compilation & Bundling Scripts

Eleven uses Bun's single-file executable compiler (`bun build --compile`) to bundle TypeScript sources into standalone native binaries, paired with platform-specific directory layouts (`Resources/` and `Contents/Resources/`).

### macOS Bundling (`script/bundle-macos`)
The macOS packaging script compiles `src/bundled.ts` into `Eleven.app/Contents/MacOS/Eleven` and populates the resource directory with assets, skills, locales, vendor components, fonts, the GPUIX native module, the REA analysis engine workspace, and a static portable build of Rizin [app/script/bundle-macos:6-34](). It also compiles application icons using `actool` or falls back to pre-compiled assets, and constructs an `Info.plist` declaring custom document types like `app.chizi.eleven.project` [app/script/bundle-macos:35-101]().

### Windows Bundling (`script/bundle-windows`)
The Windows script runs in Git Bash, building `Eleven.exe` via `bun build --compile --target=bun-windows-x64` with custom Windows icon, title, and version metadata [app/script/bundle-windows:15-31](). It packages dependencies into `build/windows/Eleven/Resources/`, downloads or caches a portable Node.js runtime and static Windows Rizin binaries, optionally signs executables and libraries using `signtool.exe` with a certificate provided via `WINDOWS_CERT_PFX`, and compresses the directory into a `.zip` archive [app/script/bundle-windows:32-101]().

### Linux Bundling (`script/bundle-linux`)
The Linux script validates execution on Linux x64, compiles the binary for `bun-linux-x64`, bundles GPUIX native libraries along with required runtime system libraries (`libxkbcommon.so.0`, `libxkbcommon-x11.so.0`, `libxcb-xkb.so.1` via `patchelf`), packages the REA analysis node application, downloads Node.js runtimes, builds portable static Rizin using Meson and Ninja, and creates both a `.tar.gz` archive and an AppImage [app/script/bundle-linux:1-135]().

### Fast Local Build (`script/fast`)
For rapid iteration mirroring production compilation, `script/fast` compiles `src/bundled.ts` with minification and bytecode formatting enabled, symlinks assets, skills, locales, vendor files, GPUIX native nodes, REA sources, Rizin builds, and the local Node executable into `build/fast/Resources`, then launches the compiled binary directly [app/script/fast:1-24]().

```mermaid
graph TD
    A["src/bundled.ts"] --> B["script/bundle-macos"]
    A --> C["script/bundle-windows"]
    A --> D["script/bundle-linux"]
    A --> E["script/fast"]
    B --> F["build/Eleven.app"]
    C --> G["build/windows/Eleven"]
    D --> H["build/linux/Eleven"]
    E --> I["build/fast/bin/eleven"]
```
*Figure 1: Compilation Flow from Source to Platform Targets*

Sources: `app/script/bundle-macos` [app/script/bundle-macos:1-105](), `app/script/bundle-windows` [app/script/bundle-windows:1-101](), `app/script/bundle-linux` [app/script/bundle-linux:1-135](), `app/script/fast` [app/script/fast:1-24]()

---

## 2. GPUIX Native Module Acquisition & Building (`script/build-gpuix`)

Eleven relies on GPUIX (`@gpuix/native` and `@gpuix/react`) for its GPU-accelerated windowing and UI layer. The `script/build-gpuix` script coordinates building GPUIX from a local Zfinix fork and integrating it into the project's `node_modules` structure [app/script/build-gpuix:1-15]().

```mermaid
graph TD
    A["script/build-gpuix"] -->|"--dev"| B["bun run build"]
    A -->|"--js-only"| C["bun run build:js"]
    A -->|"default"| D["bun run build:release"]
    B --> E["Copy packages/native and packages/react"]
    C --> E
    D --> E
    E --> F["node_modules/@gpuix/native"]
    F --> G["codesign (macOS)"]
```
*Figure 2: GPUIX Build and Installation Pipeline*

The script detects the current host OS (`Darwin`, `Linux`, or `MINGW`/`MSYS`/`CYGWIN`), executes the appropriate build target within the GPUIX repository, copies distribution assets, JavaScript bindings, type definitions, and WebAssembly bundles into `node_modules/@gpuix`, and places platform-specific shared native nodes (`gpuix-native.*.node`) into their corresponding target directories [app/script/build-gpuix:13-50](). On macOS, it explicitly re-signs the copied native node binary to satisfy `dlopen` requirements [app/script/build-gpuix:45-48]().

Sources: `app/script/build-gpuix` [app/script/build-gpuix:1-50]()

---

## 3. Code Signing, Packaging & Notarization (`script/package`)

The macOS release packaging pipeline (`script/package`) handles code signing with hardened runtimes, secure timestamps, notarization, stapling, and distribution zip creation [app/script/package:1-7]().

```mermaid
graph TD
    A["script/package"] --> B["script/bundle-macos"]
    B --> C["find & sign nested Mach-O binaries"]
    C --> D["sign node/bin/node with entitlements"]
    D --> E["sign Eleven.app main binary & bundle"]
    E --> F["ditto create zip archive"]
    F --> G["xcrun notarytool submit"]
    G --> H["xcrun stapler staple Eleven.app"]
    H --> I["spctl --assess verification"]
```
*Figure 3: macOS Signing, Notarization and Stapling Flow*

### Execution Phases
1. **Bundle Generation**: Invokes `script/bundle-macos` to construct `build/Eleven.app` [app/script/package:18-19]().
2. **Granular Code Signing**: Locates every nested Mach-O binary within `Contents/` (processing deepest paths first), signing helper tools like `node/bin/node` with specific entitlements (`script/Eleven.entitlements`) and standard binaries with runtime options and secure timestamps [app/script/package:21-44]().
3. **Archival**: Compresses the signed `.app` bundle into a release `.zip` using `ditto` [app/script/package:46-47]().
4. **Notarization & Stapling**: When a valid `ELEVEN_SIGN_IDENTITY` and notarization profile are provided, submits the archive to Apple via `xcrun notarytool` (or `asc`), polls for completion, staples the notarization ticket to `Eleven.app` across multiple retry attempts, and validates execution permissions via `spctl` [app/script/package:49-66]().

Sources: `app/script/package` [app/script/package:1-70]()

---

## 4. Icons, Manifests & Asset Management

All platform packages embed static asset trees necessary for runtime execution, offline functionality, and OS integration.

* **Assets & Fonts**: Icons (`icon-light.png`, `Eleven.ico`), theme tokens, and typography (rendered via custom font components) are bundled under `Resources/assets/` and `Resources/fonts/` [app/script/bundle-macos:12-16](), [app/script/bundle-windows:32-36](), [app/script/bundle-linux:26-30]().
* **Skills & Locales**: Agent skill playbooks (`app/skills/SKILL.md`) and internationalization dictionaries (`app/locales/`) are copied verbatim into resource directories to support multi-language schemas and agent prompting [app/script/bundle-macos:13-14](), [app/script/bundle-windows:33-34](), [app/script/bundle-linux:27-28]().
* **Desktop Integration**: Linux builds generate an `eleven.desktop` entry point and desktop metadata linking binary execution paths with registered application icons and categories (`Development`) [app/script/bundle-linux:105-116]().
* **Document Type Associations**: macOS `Info.plist` defines custom Uniform Type Identifiers (`UTExportedTypeDeclarations`) mapping the `.eleven` project extension to `app.chizi.eleven.project` and registers document viewer roles for Mach-O binaries, application bundles, and Unix executables [app/script/bundle-macos:60-93]().

Sources: `app/script/bundle-macos` [app/script/bundle-macos:12-101](), `app/script/bundle-windows` [app/script/bundle-windows:32-36](), `app/script/bundle-linux` [app/script/bundle-linux:26-30](), [app/script/bundle-linux:105-116]()

---

# Page: CI, Installers & Updates

# CI, Installers & Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/install-windows.yml](.github/workflows/install-windows.yml)
- [.github/workflows/mirror.yml](.github/workflows/mirror.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [app/script/Eleven.ico](app/script/Eleven.ico)
- [app/script/macos-icon/Assets.car](app/script/macos-icon/Assets.car)
- [app/script/macos-icon/Eleven.icns](app/script/macos-icon/Eleven.icns)
- [app/src/lib/update.ts](app/src/lib/update.ts)
- [app/tests/version.test.ts](app/tests/version.test.ts)
- [install.ps1](install.ps1)
- [install.sh](install.sh)

</details>



## Purpose and Scope
This page covers the infrastructure responsible for building, testing, packaging, distributing, and updating Eleven across macOS, Linux, and Windows. It details the GitHub Actions workflows (`ci.yml`, `release.yml`, `mirror.yml`, `install-windows.yml`), the standalone shell and PowerShell installer scripts (`install.sh`, `install.ps1`), the background update checker and process swapper (`app/src/lib/update.ts`), and the asset mirroring pipeline utilizing Cloudflare R2.

---

## 1. Continuous Integration & Release Pipelines (GitHub Actions)
Eleven utilizes GitHub Actions to execute automated typechecks, compile external dependencies (such as `rea` and `gpuix`), and package the desktop application for multiple platforms.

The continuous integration workflow is defined in `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-31](). It runs matrix jobs across `ubuntu-22.04` and `macos-15` [.github/workflows/ci.yml:10-14](), pulling the `gpuix` engine submodule [.github/workflows/ci.yml:20-24](), installing dependencies via Bun [.github/workflows/ci.yml:25-28](), and performing type validation (`bunx tsc --noEmit --noUnusedLocals`) [.github/workflows/ci.yml:31]().

The release workflow `.github/workflows/release.yml` [.github/workflows/release.yml:1-182]() handles building production artifacts upon tag pushes matching `v*` [.github/workflows/release.yml:4-5](). It coordinates parallel jobs for `macos`, `linux`, and `windows` [.github/workflows/release.yml:17,109,170](), downloading and caching toolchains, compiling the REA backend bridge (`npm run build:cached`) [.github/workflows/release.yml:40](), compiling GPUIX via `script/build-gpuix` [.github/workflows/release.yml:63,153](), handling code signing keys/notarization on macOS [.github/workflows/release.yml:64-93](), and producing final `.zip`, `.tar.gz`, or `.AppImage` packages [.github/workflows/release.yml:103-107,162-168]().

```mermaid
graph TD
    PR[PullRequestOrPush] --> CI["ci.yml (typecheck)"]
    CI --> Matrix[MatrixOS Ubuntu/macOS]
    Matrix --> Tsc["bunx tsc --noEmit"]
    
    Tag[TagPush v*] --> Release["release.yml"]
    Release --> MacJob[macos Job]
    Release --> LinuxJob[linux Job]
    Release --> WinJob[windows Job]
    
    MacJob --> ReaBuild["Rea: npm run build:cached"]
    MacJob --> GpuiBuild["Gpui: script/build-gpuix"]
    MacJob --> Sign["macOScodesign & notarytool"]
    MacJob --> PkgMac["script/package"]

    Sources: [.github/workflows/ci.yml:1-32, .github/workflows/release.yml:1-182]
```

Sources: [.github/workflows/ci.yml:1-32, .github/workflows/release.yml:1-182]

---

## 2. Cross-Platform Installers (`install.sh` & `install.ps1`)
To simplify user onboarding without manual archive extraction, Eleven provides unattended native installation scripts for macOS and Windows.

* **macOS Installer (`install.sh`)**: Designed to be invoked via `curl -fsSL https://eleven.chizi.app/install.sh | bash` [install.sh:1-4](). It verifies the execution environment is Darwin [install.sh:16-19](), fetches the latest release metadata from Cloudflare or GitHub API [install.sh:21-33](), downloads the platform-specific `.zip` archive into a temporary directory [install.sh:39-45](), extracts it into `/Applications/Eleven.app` using `ditto` [install.sh:47-49](), strips macOS quarantine attributes via `xattr -dr com.apple.quarantine` [install.sh:50](), and opens the application [install.sh:52-53]().
* **Windows Installer (`install.ps1`)**: Designed for PowerShell via `irm https://eleven.chizi.app/install.ps1 | iex` [install.ps1:1-3](). It queries the Cloudflare mirror or GitHub releases for the latest `windows-x64.zip` asset [install.ps1:13-22](), terminates any running `Eleven` processes [install.ps1:42](), clears existing program directories at `$env:LOCALAPPDATA\Programs\Eleven` [install.ps1:11,43](), extracts the package [install.ps1:39,45](), and creates a Start Menu shortcut (`Eleven.lnk`) via `WScript.Shell` [install.ps1:50-54]().

```mermaid
graph TD
    UserScript[User Shell Invocation] --> FetchScript{Platform}
    FetchScript -->|macOS curl| BashScript["install.sh"]
    FetchScript -->|Windows irm| PsScript["install.ps1"]
    
    BashScript --> QueryMir["Query dl.chizi.app/latest.json"]
    QueryMir --> DownloadMac["Download Eleven-*-darwin.zip"]
    DownloadMac --> ExtractMac["Extract to /Applications/Eleven.app"]
    ExtractMac --> ClearQ["xattr -dr com.apple.quarantine"]
    
    PsScript --> QueryWin["Query GitHub/Mirror Release API"]
    QueryWin --> DownloadWin["Download Eleven-*-windows-x64.zip"]
    DownloadWin --> KillProc["Stop-Process -Force Eleven"]
    KillProc --> MoveDest["Move to LOCALAPPDATA\\Programs\\Eleven"]
    MoveDest --> CreateLnk["Create Start Menu Shortcut .lnk"]

    Sources: [install.sh:1-54, install.ps1:1-58]
```

Sources: [install.sh:1-54, install.ps1:1-58]

---

## 3. Update Checker & Self-Application Staging
The application self-updates in the background if enabled in settings (`currentSettings().autoUpdate`) [app/src/lib/update.ts:94-96](). 

The update lifecycle is managed inside `app/src/lib/update.ts`:
1. **`startUpdates()`**: Entry point checking if running inside a packaged `.app` bundle and whether auto-update is active [app/src/lib/update.ts:94-96]().
2. **`mirroredRelease()` / `latestRelease()`**: Queries Cloudflare's fast static mirror (`https://dl.chizi.app/latest.json`) or falls back to the GitHub Releases REST API depending on the active update channel (`Beta` vs stable) [app/src/lib/update.ts:25-55](). Version comparison utilizes `isNewer()` [app/src/lib/update.ts:8-89]() (tested in `app/tests/version.test.ts` [app/tests/version.test.ts:1-23]()).
3. **`stage()`**: Downloads the newer release archive into `cacheRoot()/update/next`, verifies cryptographic signatures via `codesign --verify` [app/src/lib/update.ts:57-69](), and records the staged version string [app/src/lib/update.ts:67]().
4. **`installOnQuit()`**: Spawns a detached shell watcher (`/bin/sh -c`) that polls the main process PID until exit, then swaps the old `.app` bundle with the staged update in `.old` backup folders before restarting [app/src/lib/update.ts:79-83]().

```mermaid
sequenceDiagram
    participant App as Eleven Desktop (app/src/lib/update.ts)
    participant Mirror as Cloudflare Mirror / GitHub API
    participant Cache as Staging Directory (cacheRoot)
    participant Watcher as Shell Watcher (/bin/sh)

    App->>Mirror: fetch latest.json / releases/latest
    Mirror-->>App: Return release version & asset URL
    App->>App: Compare versions using isNewer()
    Note over App: Newer release detected
    App->>Cache: Download ZIP & extract to STAGED_APP
    App->>Cache: Verify codesign (--verify --deep --strict)
    App->>Watcher: Spawn installOnQuit(app) (detached loop)
    Note over App: User quits or app terminates
    Watcher->>Cache: Wait for process PID termination
    Watcher->>Cache: mv Eleven.app -> Eleven.app.old
    Watcher->>Cache: mv staged next -> Eleven.app
    Watcher->>Cache: rm -rf Eleven.app.old
    Sources: [app/src/lib/update.ts:1-104]
```

Sources: [app/src/lib/update.ts:1-104]

---

## 4. Cloudflare R2 Mirroring & Asset Distribution
To ensure low-latency downloads globally and avoid GitHub API rate limits during installation and updates, Eleven mirrors all release artifacts and installer scripts to Cloudflare R2 storage.

The synchronization workflow `.github/workflows/mirror.yml` [.github/workflows/mirror.yml:1-54]() handles two distinct sync actions:
* **Install Scripts Sync**: Pushes `install.sh` and `install.ps1` to the `eleven-releases` R2 bucket on changes to `main` [.github/workflows/mirror.yml:27-38]().
* **Release Asset Mirroring**: Triggered via workflow input `tag` or workflow call, downloads release assets via GitHub CLI (`gh release download`), uploads them to R2 under version-prefixed paths, and generates a `latest.json` pointer file with a short 60-second cache header [.github/workflows/mirror.yml:39-54]().

```mermaid
graph TD
    PushMain[Push/Workflow Dispatch] --> MirrorYml[".github/workflows/mirror.yml"]
    MirrorYml --> ScriptJob[scripts Job]
    MirrorYml --> ReleaseJob[release Job]
    
    ScriptJob --> WwwR2["Upload install.sh & install.ps1 to R2 bucket"]
    
    ReleaseJob --> GhDownload["gh release download release assets"]
    GhDownload --> R2Upload["Upload binaries to eleven-releases/TAG/"]
    R2Upload --> GenJson["Generate latest.json version payload"]
    GenJson --> R2Latest["Upload latest.json to R2 (Cache-Control max-age=60)"]

    Sources: [.github/workflows/mirror.yml:1-55]
```

Sources: [.github/workflows/mirror.yml:1-55]

---

# Page: Test Suite & Harness

# Test Suite & Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/script/build-gpuix](app/script/build-gpuix)
- [app/src/lib/useNow.ts](app/src/lib/useNow.ts)
- [app/src/lib/windowActivity.ts](app/src/lib/windowActivity.ts)
- [app/src/workbench/lineCells.ts](app/src/workbench/lineCells.ts)
- [app/src/workbench/useProject.ts](app/src/workbench/useProject.ts)
- [app/tests/fixtures/isolate.ts](app/tests/fixtures/isolate.ts)
- [app/tests/harness.tsx](app/tests/harness.tsx)
- [app/tests/line-cells.test.ts](app/tests/line-cells.test.ts)
- [app/tests/m1-workbench.test.tsx](app/tests/m1-workbench.test.tsx)
- [app/tests/m2-project.test.tsx](app/tests/m2-project.test.tsx)
- [app/tests/m6-profile.test.tsx](app/tests/m6-profile.test.tsx)
- [app/tests/m8-types-ui.test.tsx](app/tests/m8-types-ui.test.tsx)
- [app/tests/suggestions-ui.test.tsx](app/tests/suggestions-ui.test.tsx)
- [app/tests/window-clock.test.tsx](app/tests/window-clock.test.tsx)
- [app/tests/workbench-menus.test.tsx](app/tests/workbench-menus.test.tsx)

</details>



This page covers the architecture, execution environment, and harness primitives for Eleven's test suite. Eleven leverages Bun's native test runner (`bun test`) [app/tests/window-clock.test.tsx:1-1]() alongside `@gpuix/react/testing` [app/tests/harness.tsx:1-1]() to execute headless integration, unit, and milestone tests across UI components, binary analysis pipelines, and agent workflows.

---

## 1. Bun Test Layout & Execution Architecture

Eleven's test suite resides primarily in `app/tests/` and is partitioned into unit tests (such as line-cell calculations and window activity hooks) and full UI milestone integration tests (exercising complete workbench views, project persistence, and GPU profiling flows). 

Tests are executed via Bun's high-performance test runner. Because Eleven renders via GPUIX (a React renderer targeting the GPU/native UI layer), running component tests requires a special test-support build of GPUIX [app/script/build-gpuix:1-6]().

```mermaid
graph TD
    A["bun test"] --> B["Test File (.test.tsx / .test.ts)"]
    B --> C["app/tests/harness.tsx<br/>Screen Class"]
    C --> D["@gpuix/react/testing<br/>createTestRoot"]
    D --> E["Headless GPUIX Test Renderer"]
    E --> F["Native Event Dispatch & Flush"]

    sub5["Sources: app/tests/harness.tsx:1-147, app/script/build-gpuix:1-6"]
    style A fill:none,stroke:none
```
Sources: `app/tests/harness.tsx:1-147`, `app/script/build-gpuix:1-6`

Unit tests like `line-cells.test.ts` validate low-level rendering logic without spinning up a full UI tree:
- `app/tests/line-cells.test.ts` tests `lineText`, `spansOf`, `chunksOf`, `columnAt`, and `cellAt` for source/assembly lines [app/tests/line-cells.test.ts:1-76]().
- `app/tests/window-clock.test.tsx` validates window activation, background pausing, and `useNow` timer synchronization using a mocked desktop context [app/tests/window-clock.test.tsx:1-58]().

Sources: `app/tests/line-cells.test.ts:1-77`, `app/tests/window-clock.test.tsx:1-59`

---

## 2. Headless Test Harness (`harness.tsx` & `Screen`)

The primary testing abstraction for UI flows is the `Screen` class defined in `app/tests/harness.tsx`. It instantiates a headless GPUIX `TestRoot` at a fixed resolution (`1440x900`) and provides synchronous and asynchronous drivers for interacting with rendered components [app/tests/harness.tsx:37-43]().

```mermaid
graph TD
    A["Test Case"] -->|new Screen().render()| B["Screen (app/tests/harness.tsx)"]
    B -->|createTestRoot| C["TestRoot (@gpuix/react/testing)"]
    B -->|until()| D["Dispatch Native Events & Flush"]
    B -->|click / rightClickWord / type| E["Simulated Mouse & Keystrokes"]

    sub6["Sources: app/tests/harness.tsx:37-147"]
    style A fill:none,stroke:none
```
Sources: `app/tests/harness.tsx:37-147`

Key methods on `Screen`:
- `render(node: ReactElement): this`: Mounts a React tree into the headless test root [app/tests/harness.tsx:40-43]().
- `until(check: () => boolean, ms): Promise<void>`: Polls the renderer by repeatedly dispatching native events and flushing updates until a predicate evaluates to true or times out [app/tests/harness.tsx:57-66]().
- `rightClickWord(word: string)`: Locates a word on screen, scrolls it into view, computes its bounding box, and simulates a right-click event (`button = 2`) precisely over the character span [app/tests/harness.tsx:68-82]().
- `click(text: string)` / `clickLabel(label: string)`: Finds an element by text or aria label and simulates a left mouse click [app/tests/harness.tsx:104-108, 129-133]().
- `type(label: string, keystrokes: string)`: Simulates complex keystroke sequences into a targeted input field [app/tests/harness.tsx:135-141]().

Sources: `app/tests/harness.tsx:37-147`

---

## 3. Fixtures & Isolation

Tests rely on modular fixtures to simulate programs, sandbox file system access, and provide mock agent behaviors without hitting external binaries or network services.

- **`isolate.ts`**: Sandboxes environment variables, project storage paths, and configuration state so tests run deterministically without polluting local user directories [app/tests/m8-types-ui.test.tsx:1-1]().
- **`sampleProgram`**: Provides mocked `Program` and `Target` definitions (`SAMPLE_PROGRAM`, `NO_GPU`) with pre-populated functions, assembly listings, and metadata for UI tests like type editing (`m8-types-ui.test.tsx`) and context menus (`workbench-menus.test.tsx`) [app/tests/m8-types-ui.test.tsx:18-34]().

Sources: `app/tests/m8-types-ui.test.tsx:1-34`, `app/tests/workbench-menus.test.tsx:1-20`

---

## 4. Milestone & UI Integration Tests

Eleven uses milestone tests (`M1`, `M2`, `M6`, `M8`) to verify major integration boundaries across the application stack.

- **`m1-workbench.test.tsx`**: Tests opening a binary target (`/bin/ls`), listing functions, switching between pseudocode and assembly listing views, clicking call links to jump between procedures, and live function filtering [app/tests/m1-workbench.test.tsx:1-144]().
- **`m2-project.test.tsx`**: Verifies project persistence by performing symbol renames and bookmarking, unmounting the workbench, re-instantiating the project from disk (`~/Library/Application Support/Eleven/projects/...`), and ensuring state survives application restarts [app/tests/m2-project.test.tsx:1-108]().
- **`m6-profile.test.tsx`**: Tests GPU trace recording, timeline navigation, and shader inspection flows using bundled test artifacts (`PhotoFilter.app`) [app/tests/m6-profile.test.tsx:1-31]().
- **`m8-types-ui.test.tsx` & `workbench-menus.test.tsx`**: Exercise context menus, type redefinition (Code, Procedure, Data, Decimal, Hexadecimal), line commenting, and undo/redo transaction transaction logs [app/tests/m8-types-ui.test.tsx:1-107](), [app/tests/workbench-menus.test.tsx:1-127]().

Sources: `app/tests/m1-workbench.test.tsx:1-145`, `app/tests/m2-project.test.tsx:1-108`, `app/tests/m6-profile.test.tsx:1-31`, `app/tests/m8-types-ui.test.tsx:1-108`, `app/tests/workbench-menus.test.tsx:1-128`

---

## 5. GPUIX Test Support Integration (`script/build-gpuix`)

To enable headless UI testing, the GPUIX framework must be built with test support. The `app/script/build-gpuix` script manages building and linking GPUIX into `node_modules/@gpuix` [app/script/build-gpuix:1-6]().

```bash
# Build GPUIX with test-support enabled (required for Eleven test suite)
./script/build-gpuix --dev
```

When invoked with `--dev`, GPUIX compiles with test hooks enabled, permitting `createTestRoot` to construct headless layout trees and synthesize pointer/keyboard events [app/script/build-gpuix:5-6, 24-25]().

Sources: `app/script/build-gpuix:1-51`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ar.md](README_ar.md)
- [README_de.md](README_de.md)
- [README_es.md](README_es.md)
- [README_fa.md](README_fa.md)
- [README_fr.md](README_fr.md)
- [README_id.md](README_id.md)
- [README_it.md](README_it.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_pl.md](README_pl.md)
- [app/src/agents/goals.ts](app/src/agents/goals.ts)
- [app/src/agents/session.ts](app/src/agents/session.ts)
- [app/src/chat/useThread.ts](app/src/chat/useThread.ts)
- [app/src/engine/binaryInfo.ts](app/src/engine/binaryInfo.ts)
- [app/src/engine/rea.ts](app/src/engine/rea.ts)
- [app/src/settings/catalog.ts](app/src/settings/catalog.ts)
- [app/src/settings/store.ts](app/src/settings/store.ts)
- [app/src/workbench/arrange.ts](app/src/workbench/arrange.ts)
- [app/src/workbench/export.ts](app/src/workbench/export.ts)
- [app/src/workbench/sidebar/SourceFiles.tsx](app/src/workbench/sidebar/SourceFiles.tsx)
- [app/src/workbench/sidebar/SourceRows.tsx](app/src/workbench/sidebar/SourceRows.tsx)
- [app/src/workbench/sidebar/parts.tsx](app/src/workbench/sidebar/parts.tsx)
- [app/src/workbench/sources.ts](app/src/workbench/sources.ts)
- [app/tests/agent-families.test.ts](app/tests/agent-families.test.ts)
- [app/tests/arrange.live.test.tsx](app/tests/arrange.live.test.tsx)
- [app/tests/arrange.test.ts](app/tests/arrange.test.ts)
- [app/tests/goals.test.ts](app/tests/goals.test.ts)
- [app/tests/rea-analysis-cache.test.ts](app/tests/rea-analysis-cache.test.ts)
- [app/tests/rea-objc.test.ts](app/tests/rea-objc.test.ts)
- [app/tests/rea-open.test.ts](app/tests/rea-open.test.ts)
- [docs/mcp-tools.md](docs/mcp-tools.md)
- [docs/skills.md](docs/skills.md)

</details>



## Purpose and Scope

This page provides technical definitions and implementation details for Eleven-specific subsystems, protocols, engine bridges, and workspace primitives. Each term is mapped to its underlying code implementation, data structures, and architectural role within the codebase.

Sources: `README.md:24-45`(), `app/src/engine/rea.ts:37-61`()

---

## Core Engine & Protocol Terms

### ACP (Agent Client Protocol)
The standardized communication protocol used by Eleven to interface with external AI coding assistants (such as Claude, Codex, Cursor, or custom agents) [README.md:24-30](). Implemented via the SDK adapter layer, ACP handles session lifecycle, streaming token buffers, and user permission hooks.
- **Key Implementation:** `app/src/agents/session.ts` [app/src/agents/session.ts:1-7]()

### MCP (Model Context Protocol)
A protocol utilized by Eleven to expose internal reverse-engineering capabilities, project state, and tools to connected agents [README.md:24-27](). Eleven acts as both an MCP client (connecting to REA and custom tool servers) and an MCP server (`ELEVEN_SERVER`) exposing workspace manipulation tools [app/src/agents/session.ts:36-40]().
- **Key Implementation:** `app/src/agents/session.ts` [app/src/agents/session.ts:36-105]()

### REA (Reverse Engineering Adapter)
The intermediate Node.js/TypeScript bridge process (`rea`) that wraps static analysis suites—principally Ghidra—and exposes them over standard input/output via MCP [README.md:26](), [app/src/engine/rea.ts:1-61](). REA manages binary parsing, multi-timeout limits, memory bounds (`GHIDRA_MAXMEM`), and decompiler worker pools.
- **Key Implementation:** `app/src/engine/rea.ts` [app/src/engine/rea.ts:1-121]()

### GPUIX
The high-performance rendering bridge (`@gpuix/react`) that maps React component trees directly onto Rust's GPU-accelerated GPUI framework, powering Eleven's native desktop UI window management [README.md:26]().
- **Key Implementation:** external dependency referenced across UI and window bootstrap sequences.

### Ghidra
The primary heavy-weight static analysis and decompilation engine used by Eleven [README.md:26](). It is invoked via REA to parse Mach-O, ELF, and PE binaries, perform deep graph analysis, and generate C-like pseudocode.
- **Key Implementation:** `app/src/engine/rea.ts` [app/src/engine/rea.ts:23-52]()

### Rizin
An alternative, lightweight binary analysis backend used when fast target ingestion (opening files in seconds) is prioritized over deep Ghidra pseudocode analysis [README.md:26]().
- **Key Implementation:** `app/src/chat/useThread.ts` [app/src/chat/useThread.ts:123-131]()

### JADX
The external analysis backend utilized for parsing Android applications (APK, DEX, and split bundles) to extract Java source trees, smali instructions, manifest configurations, and resource strings [README.md:25](), [app/src/chat/useThread.ts:19]().
- **Key Implementation:** `app/src/engine/jadx.ts`

Sources: `README.md:24-27`(), `app/src/engine/rea.ts:1-121`(), `app/src/agents/session.ts:36-105`()

---

### Protocol & Engine Stack

```mermaid
graph TD
    UI["GPUIX React Layer"] --> Thread["useThread.ts"]
    Thread --> ACP["ACP Agent Session"]
    Thread --> MCPServer["Eleven MCP Server"]
    ACP --> REA["REA Process Bridge"]
    REA --> Ghidra["Ghidra Engine"]
    REA --> Rizin["Rizin Engine"]
    REA --> Jadx["JADX Engine"]
    
    subg["Code Entity Space"]
    Ghidra --> Opened["Opened Target Model"]
    Rizin --> Opened
    Jadx --> Opened
    end
```
Sources: `README.md:24-27`(), `app/src/agents/session.ts:36-105`(), `app/src/engine/rea.ts:53-61`()

---

## Workspace & Analysis Entities

### Dossier
The local compilation and analysis cache directory structured around a binary's cryptographic hash (`sha256`) where REA, Ghidra analysis files, and decompress logs are stored [app/src/engine/rea.ts:107-115]().

### Target
The data model representing an open file input entity. Targets can be native binaries, multi-architecture slices, GPU compute kernels, or machine learning model files [README.md:24-39]().
- **Key Implementation:** `app/src/engine/target.ts` [app/src/engine/target.ts:1-25]()

### Workbench
The core multi-pane analytical workspace housing the function listings, source reconstruction views, control-flow graphs, and interactive debuggers [README.md:28-43]().
- **Key Implementation:** `app/src/workbench/` directory composition.

### Arrangement / Placement
The automated layout pipeline that maps reverse-engineered binary functions back to their original source files (`ArrangedFile`) using embedded debug paths, type hierarchies, and LLM-assisted semantic grouping [README.md:36](), [app/src/workbench/arrange.ts:13-40]().
- **Key Implementation:** `app/src/workbench/arrange.ts` [app/src/workbench/arrange.ts:13-146]()

### .eleven Project
The serialized project container file format holding chat histories, agent definitions, renames, bookmarks, notes, and user patches [README.md:40](). Nothing is written to disk until explicitly saved.
- **Key Implementation:** `app/src/engine/project.ts`

### Slice
A specific architecture-targeted binary extracted from a universal/fat binary file (such as Mach-O universal binaries or split APK bundles) [app/src/chat/useThread.ts:73]().
- **Key Implementation:** `app/src/engine/binaryInfo.ts`

### Walk / CFG Walk
The control-flow graph traversal subsystem used to trace basic blocks, branch conditions, and instruction execution sequences within functions [README.md:34]().
- **Key Implementation:** `app/src/workbench/` graph modules.

### Kernel
A specialized GPU compute program (CUDA PTX, HIP metadata, or Metal shader) loaded for instruction inspection, register analysis, and cross-language rewriting [README.md:38]().
- **Key Implementation:** `app/src/gpu/trace.ts`

Sources: `README.md:24-40`(), `app/src/engine/rea.ts:107-115`(), `app/src/workbench/arrange.ts:13-146`()

---

### Workbench Arrangement Pipeline

```mermaid
graph TD
    LoadProg["loadProgram.ts"] --> ParseStrings["Parse Binary Strings"]
    ParseStrings --> SrcFiles["sourceFiles.ts"]
    SrcFiles --> ArrangeEv["arrangeFromEvidence()"]
    ArrangeEv --> PlacementEval{"Placement Type"}
    PlacementEval -->|Exact Path| Exact["exact (Placement)"]
    PlacementEval -->|Type Match| Neighbour["neighbour (Placement)"]
    PlacementEval -->|Agent Inference| Guess["guess (Placement)"]
    Exact --> Arranged["Arrangement Result"]
    Neighbour --> Arranged
    Guess --> Arranged
```
Sources: `app/src/workbench/arrange.ts:13-146`(), `app/src/workbench/sources.ts:1-35`()

---

## Agent Coordination & UI State Terms

### Playbook (Skills)
Pre-packaged markdown documentation and skill definitions (`SKILL.md`) located in `app/skills` that guide agents through standard reverse-engineering tasks such as `"first-look"`, `"explain-function"`, and `"name-functions"` [README.md:44](), [app/src/settings/catalog.ts:130-136]().
- **Key Implementation:** `app/src/skills/load.ts` [app/src/skills/load.ts:1-20]()

### Keymap
The configuration subsystem allowing users to map IDE shortcut profiles (such as Hopper keys, VS Code, or custom overrides) over Eleven's command registry [app/src/settings/store.ts:67-68]().
- **Key Implementation:** `app/src/keys/keymaps.ts`

### Permission Preset
Pre-defined security matrices (`careful`, `balanced`, `free`) controlling what actions connected agents can perform autonomously (e.g., `read`, `view`, `rename`, `notes`, `patch`, `gpu`, `debug`, `shell`) [app/src/settings/store.ts:21-36]().
- **Key Implementation:** `app/src/settings/store.ts` [app/src/settings/store.ts:21-36]()

Sources: `app/src/settings/catalog.ts:130-136`(), `app/src/settings/store.ts:21-36`()