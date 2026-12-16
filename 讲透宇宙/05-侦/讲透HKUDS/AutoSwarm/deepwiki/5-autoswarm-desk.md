<!-- source: DeepWiki mcp.deepwiki.com · repo HKUDS/AutoSwarm · page 5 AutoSwarm Desk · fetched 2026-11-24 -->

# AutoSwarm Desk

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/README.md](desktop/README.md)
- [docs/assets/desk/AutoSwarm_Desk.png](docs/assets/desk/AutoSwarm_Desk.png)
- [src/autoswarm/capture.py](src/autoswarm/capture.py)
- [src/autoswarm/desk/__init__.py](src/autoswarm/desk/__init__.py)
- [src/autoswarm/desk/cli.py](src/autoswarm/desk/cli.py)
- [src/autoswarm/desk/control.py](src/autoswarm/desk/control.py)
- [src/autoswarm/desk/environment.py](src/autoswarm/desk/environment.py)
- [src/autoswarm/desk/lens.py](src/autoswarm/desk/lens.py)
- [src/autoswarm/desk/native_calls.py](src/autoswarm/desk/native_calls.py)

</details>



## Purpose and Scope
AutoSwarm Desk provides the desktop interface layer for the AutoSwarm orchestration ecosystem. It combines an Electron-based desktop application residing in `desktop/` with a read-only Python backend located in `src/autoswarm/desk/`. The desktop product allows users to interact with a private assistant, monitor main and worker conversations, handle approvals and questions, and manage system notifications without mutating core execution engine behaviors [desktop/README.md:1-10] [src/autoswarm/desk/__init__.py:1-2]. 

This page serves as a parent overview of AutoSwarm Desk. For granular technical details, refer to the child pages:
- **Desk Backend ([Desk Backend (src/autoswarm/desk)](#5.1))**
- **Electron Main Process and Renderer ([Electron Main Process and Renderer](#5.2))**
- **Desk Packaging and Release ([Desk Packaging and Release](#5.3))**

---

## 5.1. Desk Backend Architecture (`src/autoswarm/desk`)

The Python backend acts as a read-only projection layer over AutoSwarm's file-backed records and execution engine. It defines dedicated CLI subcommands under `autoswarm desk` (`[src/autoswarm/desk/cli.py:11-49]()`) to initialize controller states, manage transcripts, stream messaging interactions, and control running background assistant loops (`[src/autoswarm/desk/cli.py:51-72]()`). 

Core modules include `control.py` for managing assistant conversation lifecycles (`[src/autoswarm/desk/control.py:23-46]()`), `watch.py` for monitoring active process states, and `lens.py` along with `streams.py` for stateless event parsing and normalization (`[src/autoswarm/desk/lens.py:1-42]`). Additionally, native integration modules like `native_calls.py` and `native_history.py` read underlying session histories directly from provider stores (Claude Code, Codex, and Cursor) while `capture.py` handles optional event teeing (`[src/autoswarm/capture.py:1-44]()`).

For full implementation details, see [Desk Backend (src/autoswarm/desk)](#5.1).

```mermaid
graph TD
    UserCLI[""User Invokes CLI (autoswarm desk ...)""] --> CLIModule[""src/autoswarm/desk/cli.py: register() & dispatch()""]
    CLIModule --> ControlModule[""src/autoswarm/desk/control.py: status() / assistant() / start()""]
    ControlModule --> WatchModule[""src/autoswarm/desk/watch.py: runner_alive()""]
    ControlModule --> RecordsStorage[""Records Class / File Storage State""]
```
Sources: `src/autoswarm/desk/cli.py:11-72`, `src/autoswarm/desk/control.py:23-125`, `src/autoswarm/capture.py:1-44`

---

## 5.2. Electron Main Process and Renderer

The `desktop/` directory contains the cross-platform Electron application for macOS and Windows. The main process (`main.cjs`) initializes application windows, establishes IPC bridges via `preload.cjs`, controls native shell integrations (`shell.cjs`), manages background update checks (`updates.cjs`), and injects user environment variables on Windows (`user-env.cjs`). 

The renderer application (`app.mjs`), styled with modular CSS assets and internationalization maps, renders real-time conversation views, worker trees, approval cards, and side-panel content tabs. Communication between the renderer and the Python desk backend occurs through secure IPC wrappers that execute bounded CLI calls.

For full implementation details, see [Electron Main Process and Renderer](#5.2).

```mermaid
graph TD
    ElectronMain[""desktop/electron main.cjs""] --> PreloadBridge[""desktop/preload.cjs IPC Bridge""]
    PreloadBridge --> RendererApp[""desktop/renderer/app.mjs UI Core""]
    ElectronMain --> UpdateManager[""desktop/updates.cjs Background Check""]
    ElectronMain --> EnvInjector[""desktop/user-env.cjs Win Environment""]
```
Sources: `desktop/README.md:13-57`

---

## 5.3. Desk Packaging and Release

Packaging and distribution scripts in `desktop/package.json` manage dependency installation, Python runtime bundling (`fetch-python.cjs`), and binary packaging across macOS (ARM64/x64 DMGs) and Windows (setup executables and portable zips). GitHub Actions workflow configurations (such as `desk-release.yml`) automate tag-based releases, artifact naming, and distribution validation.

For full implementation details, see [Desk Packaging and Release](#5.3).

```mermaid
graph TD
    PackageScripts[""desktop/package.json Build Scripts""] --> PythonFetcher[""desktop/fetch-python.cjs Runtime Bundler""]
    PythonFetcher --> OSBuilds[""Target Build: dist-mac / release-mac""]
    OSBuilds --> CIWorkflow[""GitHub Actions: desk-release.yml Workflow""]
```
Sources: `desktop/README.md:13-21`

---

## Big Picture: Desk Data and Execution Flow

The AutoSwarm Desk architecture separates agent execution from visual projection. Core agent processes write JSONL event logs and call records to `AUTOSWARM_HOME`, while the Desk backend reads these records asynchronously to update UI panes without interfering with agent execution paths.

```mermaid
graph TD
    AgentRunner[""Core Agent Execution (Runner / CLI)""] --> RecordFiles[""AUTOSWARM_HOME (JSONL / State Files)""]
    RecordFiles --> NativeReader[""src/autoswarm/desk/native_calls.py""]
    NativeReader --> LensParser[""src/autoswarm/desk/lens.py: normalize()""]
    LensParser --> ElectronUI[""Electron Renderer UI (desktop/renderer/app.mjs)""]
```
Sources: `src/autoswarm/capture.py:1-10`, `src/autoswarm/desk/native_calls.py:1-30`, `src/autoswarm/desk/lens.py:42-73`, `desktop/README.md:52-57`

---

