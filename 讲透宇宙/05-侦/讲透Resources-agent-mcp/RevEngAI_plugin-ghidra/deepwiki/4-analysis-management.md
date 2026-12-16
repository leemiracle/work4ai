<!-- source: DeepWiki mcp.deepwiki.com · repo RevEngAI/plugin-ghidra · page 4 Analysis Management · fetched 2026-11-16 -->

# Analysis Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java)
- [src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java](src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java)
- [src/test/java/ai/reveng/AutoUnstripSyncTest.java](src/test/java/ai/reveng/AutoUnstripSyncTest.java)

</details>



This page provides an overview of creating, attaching, detaching, and monitoring RevEng.AI platform analyses directly from Ghidra. The analysis management subsystem coordinates user-initiated workflows such as uploading binaries, configuring analysis options, tracking background progress, and synchronizing recovered metadata (including auto-unstrip results).

As a parent page, this document outlines the high-level architecture and component relationships. For detailed technical implementations, refer to the following child pages:
- [AnalysisManagementPlugin Actions and Lifecycle](#4.1) — Menu actions, program open/close hooks, status events, portal links, detach behaviour.
- [Analysis Creation Options and Recent Analyses](#4.2) — `RevEngAIAnalysisOptionsDialog`, `AnalysisOptionsBuilder`, recent analyses browsing and attaching.
- [Analysis Logs and Progress UI](#4.3) — `AnalysisLogComponent`, `AnalysisLogConsumer` and `StartAnalysisTask` progress reporting.

---

## 4.1 AnalysisManagementPlugin Actions and Lifecycle

The [`AnalysisManagementPlugin`](ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:75-75) acts as the primary orchestrator for user actions and program lifecycle events within Ghidra. Registered as a Ghidra `ProgramPlugin` [`ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:75`]() with `PluginStatus.RELEASED` [`ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:66`]() and consuming `RevEngAIAnalysisStatusChangedEvent` [`ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:72`]() alerts, it injects context-sensitive menu items into the Ghidra tool container.

When a binary program is opened or closed, the plugin evaluates whether an active RevEng.AI analysis is associated with the program workspace. It handles registration hooks, background task triggers, and lifecycle transitions such as detaching local program states from remote portal sessions.

For detailed information on menu hooks, event consumption, and detach behaviors, see [AnalysisManagementPlugin Actions and Lifecycle](#4.1).

```mermaid
graph TD
    User["User"] -->|ClicksMenu| Amp[AnalysisManagementPlugin]
    Amp -->|ChecksProgram| Pmgr[ProgramManager]
    Amp -->|OpensDialog| OptDlg[RevEngAIAnalysisOptionsDialog]
    OptDlg -->|BuildsOptions| Task[StartAnalysisTask]
    Task -->|UpdatesState| RevSvc[GhidraRevengService]
    RevSvc -->|FiresEvent| StatusEvt[RevEngAIAnalysisStatusChangedEvent]
    StatusEvt -->|ConsumedBy| Amp

    subclass DefaultNode fill:none,stroke:none;
```
*Figure 4.1: High-level action and event flow managed by `AnalysisManagementPlugin`.*

**Sources:**
- `src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:50-75`

---

## 4.2 Analysis Creation Options and Recent Analyses

Creating a new analysis or attaching to an existing portal session requires parameter selection, such as architecture configurations, model choices, and embedding options. The plugin uses dialog components like `RevEngAIAnalysisOptionsDialog` and `AnalysisOptionsBuilder` to gather these parameters from the user prior to job submission [ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:134-136]().

Additionally, users can browse recent portal analyses to attach previously completed or running backend jobs to the current Ghidra program session via `RecentAnalysisDialog` [ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:22]().

For detailed coverage of options building, server-backed model population, and recent analysis selection workflows, see [Analysis Creation Options and Recent Analyses](#4.2).

```mermaid
graph TD
    CreateAction["Create New Action"] -->|Invokes| OptDialog[RevEngAIAnalysisOptionsDialog]
    OptDialog -->|FetchesModels| Server[RevEng.AI Server]
    OptDialog -->|ReturnsOptions| OptionsBuilder[AnalysisOptionsBuilder]
    OptionsBuilder -->|ConfiguresTask| StartTask[StartAnalysisTask]
    
    RecentAction["Recent Analyses Action"] -->|Opens| RecentDlg[RecentAnalysisDialog]
    RecentDlg -->|AttachesAnalysis| GhidraRevengSvc[GhidraRevengService]

    subclass DefaultNode fill:none,stroke:none;
```
*Figure 4.2: Interaction topology for analysis creation options and recent analysis browsing.*

**Sources:**
- `src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:126-149`

---

## 4.3 Analysis Logs and Progress UI

Long-running binary uploads and server-side analysis jobs execute in background threads using Ghidra's task infrastructure. The `StartAnalysisTask` coordinates binary packaging and remote submission, while the `AnalysisLogComponent` provides a dedicated console sink for real-time diagnostic output and progress monitoring [ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:98-144]().

Progress reporting and asynchronous notifications are handled via task consumers, status bar updaters, and background auto-unstrip polling services like `AutoUnstripSyncService`, which monitors server completion states and pulls recovered metadata back into the Ghidra database [ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java:30-65]().

For detailed breakdowns of progress UI components, log consumers, and polling implementations, see [Analysis Logs and Progress UI](#4.3).

```mermaid
graph TD
    StartTask[StartAnalysisTask] -->|StreamsLogs| LogComp[AnalysisLogComponent]
    StartTask -->|ReportsProgress| TaskMon[TaskMonitor]
    TaskMon -->|UpdatesUI| Tool[PluginTool Status]
    AnalysisComplete[Analysis Completed] -->|Triggers| UnstripSync[AutoUnstripSyncService]
    UnstripSync -->|PollsStatus| Api[TypedApiInterface]
    Api -->|ReturnsComplete| SyncUpdate[GhidraRevengService syncAnalysisUpdates]

    subclass DefaultNode fill:none,stroke:none;
```
*Figure 4.3: Background execution pipeline from analysis task launching to post-completion auto-unstrip synchronization.*

**Sources:**
- `src/main/java/ai/reveng/toolkit/ghidra/plugins/AnalysisManagementPlugin.java:98-148`
- `src/main/java/ai/reveng/toolkit/ghidra/core/services/sync/AutoUnstripSyncService.java:30-65`

---

