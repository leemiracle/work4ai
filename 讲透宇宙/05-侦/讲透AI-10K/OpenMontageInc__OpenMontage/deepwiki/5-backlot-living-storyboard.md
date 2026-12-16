<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMontageInc/OpenMontage · page 5 Backlot Living Storyboard · fetched 2026-11-19 -->

# Backlot Living Storyboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/launch.json](.claude/launch.json)
- [backlot/README.md](backlot/README.md)
- [backlot/server.py](backlot/server.py)
- [backlot/state.py](backlot/state.py)
- [backlot/ui/board.css](backlot/ui/board.css)
- [backlot/ui/board.html](backlot/ui/board.html)
- [backlot/ui/board.js](backlot/ui/board.js)
- [backlot/ui/index.html](backlot/ui/index.html)
- [backlot/ui/lib.js](backlot/ui/lib.js)
- [backlot/ui/library.js](backlot/ui/library.js)
- [tests/backlot/test_state.py](tests/backlot/test_state.py)
- [tests/backlot/test_ui_bug_bash.py](tests/backlot/test_ui_bug_bash.py)

</details>



The Backlot Living Storyboard provides a read-only local monitoring UI for OpenMontage production runs. It surfaces pipeline progress, stage rails, gates, checkpoints, live tool events, screenplay cards, and media artifacts by reading directly from local project directories without ever modifying project state or blocking agent execution.

For detailed breakdown, refer to the child pages:
- [Board State Derivation](#5.1) — load_board_state, checkpoints/artifacts parsing, stage rail, gates, stall detection, storyboard join, project library summaries.
- [Server, SSE & Web UI](#5.2) — FastAPI endpoints, ChangeHub SSE fan-out, watchfiles, thumbnails/media serving, and the vanilla-JS board/library SPA.
- [Backlot Tooling & Simulation Scripts](#5.3) — scripts/backlot_simulate_run.py, screenshot/visual-eval/watch-capture harnesses and their tests.

Sources: `backlot/README.md:1-64`

## Core Architecture & Data Flow

Backlot operates entirely on a read-only disk inspection model. The server observes `projects/` directory modifications using file watching and pushes lightweight update notifications to the browser SPA via Server-Sent Events (SSE), which then triggers dynamic board state re-derivation.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      UserRequest["Production Run Monitor"]
      LivingStoryboard["Living Storyboard UI"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
      ProjectsDir["projects/ Directory"]
      LoadBoardState["backlot/state.py:load_board_state()"]
      FastAPIApp["backlot/server.py:create_app()"]
      WatchFiles["backlot/server.py:_watch_projects()"]
      ChangeHub["backlot/server.py:ChangeHub"]
      ClientJS["backlot/ui/board.js"]
    end
    UserRequest --> LivingStoryboard
    LivingStoryboard --> FastAPIApp
    FastAPIApp --> LoadBoardState
    ProjectsDir --> WatchFiles
    WatchFiles --> ChangeHub
    ChangeHub --> FastAPIApp
    FastAPIApp --> ClientJS
    LoadBoardState --> ClientJS
```
Sources: `backlot/server.py:1-176`, `backlot/state.py:1-50`

## 5.1 Board State Derivation

The board state derivation engine translates raw directory contents, stage checkpoints, and event logs into a coherent, renderable data structure. It operates defensively under the principle of "never block, never break," ensuring that malformed files or missing assets degrade gracefully.

For complete details on checkpoint parsing, stage rails, gate detection, stall timeouts, storyboard joins, and project library aggregation, see [Board State Derivation](#5.1).

Sources: `backlot/state.py:1-40`, `tests/backlot/test_state.py:1-54`

## 5.2 Server, SSE & Web UI

The server layer is built on FastAPI and exposes REST endpoints for project summaries and state payloads alongside an SSE change feed powered by `watchfiles`. The single-page application (SPA) client uses modern vanilla JavaScript components to render slate headers, stage rails, audio waveforms, and interactive media players with dark/light themes.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      ClientBrowser["Browser SPA Client"]
      LiveFeed["Live Event Stream"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
      FastAPIApp["backlot/server.py:create_app()"]
      ChangeHubClass["backlot/server.py:ChangeHub"]
      BoardJS["backlot/ui/board.js"]
      LibraryJS["backlot/ui/library.js"]
    end
    ClientBrowser --> FastAPIApp
    FastAPIApp --> ChangeHubClass
    ChangeHubClass --> LiveFeed
    LiveFeed --> BoardJS
    LiveFeed --> LibraryJS
```
Sources: `backlot/server.py:51-82`, `backlot/ui/board.js:1-22`, `backlot/ui/library.js:1-15`

For complete details on FastAPI endpoints, SSE fan-out architecture, thumbnail generation, and SPA routing, see [Server, SSE & Web UI](#5.2).

Sources: `backlot/server.py:1-194`, `backlot/ui/board.js:1-108`

## 5.3 Backlot Tooling & Simulation Scripts

Tooling scripts such as `scripts/backlot_simulate_run.py` generate synthetic production runs to test board responsiveness, simulate live progress, and drive visual evaluation suites. Automated browser test harnesses validate mobile/tablet responsiveness and approval UI interactions.

For full documentation on simulation scripts, screenshot capture utilities, and UI bug bash tests, see [Backlot Tooling & Simulation Scripts](#5.3).

Sources: `backlot/README.md:39-44`, `tests/backlot/test_ui_bug_bash.py:1-135`

---

