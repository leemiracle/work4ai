<!-- source: DeepWiki mcp.deepwiki.com · repo ever-co/ever-gauzy · page 6 Desktop Applications · fetched 2026-11-17 -->

# Desktop Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop-timer/src/app/app.component.ts](apps/desktop-timer/src/app/app.component.ts)
- [apps/desktop-timer/src/app/app.service.ts](apps/desktop-timer/src/app/app.service.ts)
- [apps/desktop-timer/src/index.ts](apps/desktop-timer/src/index.ts)
- [apps/desktop/src/index.ts](apps/desktop/src/index.ts)
- [apps/server-api/src/index.ts](apps/server-api/src/index.ts)
- [apps/server/src/index.ts](apps/server/src/index.ts)
- [packages/desktop-ui-lib/src/lib/settings/settings.component.html](packages/desktop-ui-lib/src/lib/settings/settings.component.html)
- [packages/desktop-ui-lib/src/lib/settings/settings.component.scss](packages/desktop-ui-lib/src/lib/settings/settings.component.scss)
- [packages/desktop-ui-lib/src/lib/settings/settings.component.ts](packages/desktop-ui-lib/src/lib/settings/settings.component.ts)
- [packages/desktop-ui-lib/src/lib/settings/settings.module.ts](packages/desktop-ui-lib/src/lib/settings/settings.module.ts)
- [packages/desktop-ui-lib/src/lib/tasks/tasks.component.html](packages/desktop-ui-lib/src/lib/tasks/tasks.component.html)
- [packages/desktop-ui-lib/src/lib/tasks/tasks.component.scss](packages/desktop-ui-lib/src/lib/tasks/tasks.component.scss)
- [packages/desktop-ui-lib/src/lib/tasks/tasks.component.ts](packages/desktop-ui-lib/src/lib/tasks/tasks.component.ts)
- [packages/desktop-ui-lib/src/lib/tasks/tasks.module.ts](packages/desktop-ui-lib/src/lib/tasks/tasks.module.ts)
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.html](packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.html)
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.scss](packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.scss)
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts](packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts)
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.service.ts](packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.service.ts)
- [packages/desktop-ui-lib/src/lib/utils/color-adapter.ts](packages/desktop-ui-lib/src/lib/utils/color-adapter.ts)

</details>



This document describes the Electron-based desktop applications in the Ever Gauzy platform, including their architecture, IPC communication patterns, offline capabilities, and key components. The platform includes three desktop variants: Desktop Timer, Desktop Full App, and Desktop Server App, all sharing common UI libraries and services.

For information about the web-based Angular application, see [Frontend Architecture](#5). For backend API services, see [Backend Architecture](#4).

---

## Desktop Architecture Overview

The desktop applications are built using Electron, with a clear separation between the main process (Node.js) and renderer process (Angular). Shared UI components live in `packages/desktop-ui-lib`, while Electron-specific services reside in `packages/desktop-libs`.

**Diagram: Desktop Application Architecture**

```mermaid
graph TB
    subgraph "Desktop Applications"
        DesktopTimer["apps/desktop-timer<br/>Lightweight Time Tracker"]
        DesktopFull["apps/desktop<br/>Full App with Local Server"]
        DesktopServer["apps/server<br/>Server-only Mode"]
    end
    
    subgraph "Electron Main Process"
        MainIndex["index.ts<br/>Main Entry Point"]
        AppWindowManager["AppWindowManager<br/>Window Lifecycle"]
        IpcMainHandler["ipcMainHandler<br/>IPC Message Router"]
        DesktopUpdater["DesktopUpdater<br/>Auto-update Logic"]
        LocalStore["LocalStore<br/>Config Persistence"]
        ProviderFactory["ProviderFactory<br/>Database Connection"]
    end
    
    subgraph "Electron Renderer Process"
        Angular["Angular Application"]
        TimeTrackerComponent["TimeTrackerComponent<br/>Main UI"]
        SettingsComponent["SettingsComponent<br/>Configuration UI"]
        ElectronService["ElectronService<br/>IPC Bridge"]
    end
    
    subgraph "Shared Packages"
        DesktopUILib["packages/desktop-ui-lib<br/>Reusable Angular Components"]
        DesktopLibs["packages/desktop-libs<br/>Electron Services"]
    end
    
    subgraph "Native Features"
        ScreenCapture["desktopCapturer<br/>Screenshot API"]
        Notifications["Notification API"]
        TrayIcon["Tray/Menu"]
        AutoLaunch["Login Items"]
    end
    
    DesktopTimer --> MainIndex
    DesktopFull --> MainIndex
    DesktopServer --> MainIndex
    
    MainIndex --> AppWindowManager
    MainIndex --> IpcMainHandler
    MainIndex --> DesktopUpdater
    MainIndex --> LocalStore
    MainIndex --> ProviderFactory
    
    AppWindowManager --> Angular
    Angular --> TimeTrackerComponent
    Angular --> SettingsComponent
    Angular --> ElectronService
    
    ElectronService --> IpcMainHandler
    
    TimeTrackerComponent --> DesktopUILib
    SettingsComponent --> DesktopUILib
    
    MainIndex --> ScreenCapture
    MainIndex --> Notifications
    MainIndex --> TrayIcon
    MainIndex --> AutoLaunch
    
    IpcMainHandler --> DesktopLibs
```

**Sources:**
- [apps/desktop-timer/src/index.ts:1-821]()
- [apps/desktop/src/index.ts:1-925]()
- [apps/server/src/index.ts:1-570]()

---

## Application Variants

The platform provides three desktop application variants, each optimized for different use cases.

| Application | Path | Purpose | Key Features |
|------------|------|---------|--------------|
| **Desktop Timer** | `apps/desktop-timer` | Lightweight time tracking client | Time tracking, screenshots, connects to remote API |
| **Desktop Full** | `apps/desktop` | Full-featured desktop app | Local server option, full Gauzy UI, time tracking |
| **Desktop Server** | `apps/server` | Server-only mode | Embedded API server, admin UI, no time tracking |

### Desktop Timer

The Desktop Timer is a minimal Electron application focused solely on time tracking. It connects to a remote Gauzy API server.

```mermaid
graph LR
    DesktopTimer["Desktop Timer App"]
    TimeTrackerUI["TimeTrackerComponent"]
    SettingsUI["SettingsComponent"]
    RemoteAPI["Remote Gauzy API"]
    
    DesktopTimer --> TimeTrackerUI
    DesktopTimer --> SettingsUI
    TimeTrackerUI --> RemoteAPI
    SettingsUI --> RemoteAPI
```

**Key characteristics:**
- Minimal footprint (~150MB installed)
- No embedded server
- Requires external Gauzy API
- Optimized for employee time tracking

**Sources:**
- [apps/desktop-timer/src/index.ts:1-821]()
- [apps/desktop-timer/src/app/app.component.ts:1-196]()

### Desktop Full

The Desktop Full application includes an optional embedded Gauzy API server, allowing it to run completely offline.

```mermaid
graph TB
    DesktopFull["Desktop Full App"]
    
    subgraph "Optional Modes"
        IntegratedMode["Integrated Mode<br/>Embedded API Server"]
        CustomMode["Custom Mode<br/>Connect to Remote API"]
    end
    
    subgraph "Embedded Components"
        LocalAPI["Local API Server<br/>fork() Node Process"]
        LocalDB["SQLite Database<br/>gauzy.sqlite3"]
    end
    
    DesktopFull --> IntegratedMode
    DesktopFull --> CustomMode
    IntegratedMode --> LocalAPI
    LocalAPI --> LocalDB
```

**Key characteristics:**
- Can run with embedded local server
- Supports both SQLite and PostgreSQL
- Full Gauzy web UI included
- Time tracker UI available

**Sources:**
- [apps/desktop/src/index.ts:267-431]()
- [apps/desktop/src/index.ts:554-635]()

### Desktop Server

The Desktop Server is designed for running a Gauzy server instance with a management UI.

**Key characteristics:**
- Server management interface
- No time tracking features
- Proxy configuration support
- Database administration

**Sources:**
- [apps/server/src/index.ts:1-570]()

---

## Electron Main Process

The main process is the heart of each desktop application, managing windows, handling IPC, and interfacing with native OS features.

**Diagram: Main Process Initialization Flow**

```mermaid
sequenceDiagram
    participant AppReady as app.on('ready')
    participant Init as initializeAppManager
    participant DB as setupDatabase/initialDatabase
    participant Splash as launchSplashScreen
    participant Menu as initialApplicationMenu
    participant Window as createTimeTrackerWindow
    participant Updater as setupUpdater
    participant IPC as ipcMainHandler
    
    AppReady->>Init: Initialize AppWindowManager
    Init->>DB: Setup database connection
    DB->>DB: ProviderFactory.createDatabase()
    DB->>DB: provider.migrate()
    AppReady->>Splash: Show splash screen
    Splash->>Window: Create main window
    AppReady->>Menu: Set application menu
    Menu->>Window: Show window
    Window->>Splash: Close splash
    AppReady->>Updater: Initialize auto-updater
    AppReady->>IPC: Setup IPC handlers
```

**Sources:**
- [apps/desktop-timer/src/index.ts:404-445]()
- [apps/desktop/src/index.ts:554-635]()

### Window Management

The `AppWindowManager` class provides centralized window lifecycle management.

**Key window creation functions:**
- `createTimeTrackerWindow()` - Creates the main time tracker window
- `createSettingsWindow()` - Creates the settings dialog
- `createGauzyWindow()` - Creates the full Gauzy UI window (Desktop Full only)
- `createAboutWindow()` - Creates the about dialog

**Sources:**
- [apps/desktop-timer/src/index.ts:227-230]()
- [apps/desktop/src/index.ts:147-150]()

### Database Initialization

Desktop applications use `ProviderFactory` to manage database connections. SQLite is the default, with PostgreSQL support in Desktop Full and Desktop Server.

```typescript
// Database setup flow
const provider = ProviderFactory.instance;
const knex = provider.connection;

// Set WAL mode for SQLite
await knex.raw(`pragma journal_mode = WAL;`);

// Create database and run migrations
await provider.createDatabase();
await provider.migrate();
```

**Sources:**
- [apps/desktop-timer/src/index.ts:340-355]()
- [apps/desktop/src/index.ts:513-530]()

### Application Menu

The `AppMenu` class builds platform-specific menus with internationalization support.

**Menu structure:**
- Application menu (macOS) / File menu
- Window menu (Settings, About)
- Help menu

**Sources:**
- [apps/desktop-timer/src/index.ts:303-318]()
- [apps/desktop/src/index.ts:426-428]()

---

## IPC Communication

Inter-Process Communication (IPC) is the mechanism for bidirectional messaging between the main and renderer processes.

**Diagram: IPC Message Flow**

```mermaid
graph TB
    subgraph "Renderer Process"
        ElectronService["ElectronService<br/>ipcRenderer wrapper"]
        Component["Angular Component"]
    end
    
    subgraph "IPC Channel"
        Send["ipcRenderer.send()"]
        On["ipcRenderer.on()"]
        Invoke["ipcRenderer.invoke()"]
        Handle["ipcMain.handle()"]
    end
    
    subgraph "Main Process"
        IpcMainHandler["ipcMainHandler<br/>Message Router"]
        IpcTimer["ipcTimer<br/>Timer Events"]
        NativeAPI["Native APIs"]
    end
    
    Component --> ElectronService
    ElectronService --> Send
    ElectronService --> Invoke
    
    Send --> IpcMainHandler
    Invoke --> Handle
    
    IpcMainHandler --> NativeAPI
    IpcTimer --> On
    
    On --> ElectronService
    Handle --> ElectronService
```

**Sources:**
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts:919-1229]()

### Key IPC Channels

| Channel | Direction | Purpose |
|---------|-----------|---------|
| `timer_tracker_show` | Main → Renderer | Initialize tracker with config |
| `timer_push` | Main → Renderer | Update timer state |
| `start_from_tray` | Main → Renderer | Start timer from tray |
| `stop_from_tray` | Main → Renderer | Stop timer from tray |
| `take_screenshot` | Main → Renderer | Capture screenshot |
| `server_is_ready` | Renderer → Main | Notify server started |
| `app_is_init` | Renderer → Main | App initialization complete |
| `restart_app` | Renderer → Main | Restart application |
| `PREFERRED_LANGUAGE` | Bidirectional | Language selection |

**Sources:**
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts:919-1229]()
- [apps/desktop-timer/src/index.ts:457-484]()

### IpcMainHandler

The `ipcMainHandler` function in `packages/desktop-libs` sets up all IPC listeners for the main process.

**Key responsibilities:**
- Setup server configuration
- Restart application
- Database connection testing
- Additional settings persistence
- Launch on startup configuration

**Sources:**
- [apps/desktop-timer/src/index.ts:444]()
- [apps/desktop/src/index.ts:621]()

### IpcTimer

The `ipcTimer` function handles all time-tracking-specific IPC events.

**Key events:**
- Timer state synchronization
- Screenshot capture coordination
- Time slot updates
- Notification triggers

**Sources:**
- [apps/desktop-timer/src/index.ts:467-480]()
- [apps/desktop/src/index.ts:668-681]()

---

## Time Tracker Component

The `TimeTrackerComponent` is the primary UI for time tracking, shared across desktop applications via `packages/desktop-ui-lib`.

**Diagram: TimeTrackerComponent Architecture**

```mermaid
graph TB
    subgraph "TimeTrackerComponent"
        Template["time-tracker.component.html"]
        Component["TimeTrackerComponent<br/>Main Controller"]
        Service["TimeTrackerService<br/>API Communication"]
        Store["TimeTrackerStore<br/>Akita State"]
    end
    
    subgraph "Sub-Components"
        OrgSelector["OrganizationSelectorComponent"]
        TrackerForm["TimeTrackerFormComponent"]
        TrackerStatus["TimeTrackerStatusComponent"]
        ActivityWatch["ActivityWatchComponent"]
    end
    
    subgraph "Feature Services"
        ClientSelector["ClientSelectorService"]
        ProjectSelector["ProjectSelectorService"]
        TaskSelector["TaskSelectorService"]
        TeamSelector["TeamSelectorService"]
        NoteService["NoteService"]
    end
    
    subgraph "Supporting Services"
        ElectronService["ElectronService"]
        TimeSlotQueue["TimeSlotQueueService"]
        AlwaysOn["AlwaysOnService"]
        ImageViewer["ImageViewerService"]
    end
    
    Template --> Component
    Component --> Service
    Component --> Store
    
    Component --> OrgSelector
    Component --> TrackerForm
    Component --> TrackerStatus
    Component --> ActivityWatch
    
    Component --> ClientSelector
    Component --> ProjectSelector
    Component --> TaskSelector
    Component --> TeamSelector
    Component --> NoteService
    
    Component --> ElectronService
    Component --> TimeSlotQueue
    Component --> AlwaysOn
    Component --> ImageViewer
```

**Sources:**
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts:118-142]()

### Timer State Management

The component uses Akita for reactive state management with `TimeTrackerStore` and `TimeTrackerQuery`.

**Key state properties:**
```typescript
interface TimeTrackerState {
  isExpanded: boolean;      // UI expansion state
  isRefreshing: boolean;    // Refresh indicator
  isEditing: boolean;       // Edit mode
  ignition: {               // Timer lifecycle state
    state: IgnitionState;   // STARTING, STOPPING, RESTARTING, etc.
    data: any;
  };
}
```

**Sources:**
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts:103]()
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts:787-840]()

### Timer Toggle Flow

**Diagram: Timer Start/Stop Flow**

```mermaid
sequenceDiagram
    participant User
    participant Component as TimeTrackerComponent
    participant Toggle as toggleStart()
    participant IToggle as _toggle()
    participant API as TimeTrackerService
    participant IPC as ElectronService
    participant Main as Main Process
    
    User->>Component: Click start button
    Component->>Toggle: toggleStart(true)
    Toggle->>Toggle: Validate permissions
    Toggle->>IToggle: Execute toggle
    
    alt Online Mode
        IToggle->>IPC: UPDATE_SYNC_STATE (SYNCING)
        IToggle->>API: toggleApiStart()
        API-->>IToggle: ITimeLog
        IToggle->>IPC: UPDATE_SYNC_STATE (SYNCED)
    else Offline Mode
        IToggle->>IToggle: Mark isStartedOffline
        IToggle->>IPC: UPDATE_SYNC_STATE (FAILED)
    end
    
    IToggle->>IPC: UPDATE_SYNCED_TIMER
    IToggle->>Component: getTimerStatus()
    Component->>Main: Start screenshot interval
```

**Sources:**
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts:481-621]()
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts:1248-1318]()

### Screenshot Capture

Screenshot capture is coordinated between renderer and main processes.

**Capture flow:**
1. Main process sends `take_screenshot` event with interval
2. Renderer captures screen using `desktopCapturer.getSources()`
3. Screenshot data sent back to main via `save_screen_shoot`
4. Main process stores in local database and queues for upload
5. Screenshot displayed in UI via `show_last_capture`

**Sources:**
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts:1005-1041]()
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts:1049-1066]()

### Remote Timer Synchronization

The component synchronizes with remote timer state from the API server.

```typescript
// Listen for remote timer changes
this._timeTrackerStatus.external$
  .pipe(
    filter((remoteTimer: IRemoteTimer) => {
      // Only sync if local and remote are different
      return this.xor(this.start, remoteTimer.running) 
        && !this._isLockSyncProcess;
    }),
    tap(async (remoteTimer: IRemoteTimer) => {
      // Update local state to match remote
      this.timeTrackerFormService.setState({
        clientId: remoteTimer.lastLog.organizationContactId,
        teamId: remoteTimer.lastLog.organizationTeamId,
        projectId: remoteTimer.lastLog.projectId,
        note: remoteTimer.lastLog.description,
        taskId: remoteTimer.lastLog.taskId
      });
      await this.toggleStart(remoteTimer.running, false);
    })
  )
  .subscribe();
```

**Sources:**
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts:695-727]()

---

## Settings Component

The `SettingsComponent` provides comprehensive configuration management for desktop applications.

**Diagram: Settings Component Structure**

```mermaid
graph TB
    subgraph "SettingsComponent"
        Template["settings.component.html"]
        Component["SettingsComponent"]
        Service["SetupService"]
    end
    
    subgraph "Configuration Categories"
        ScreenCapture["Screen Capture Settings"]
        Timer["Timer Settings"]
        Update["Update Settings"]
        Advanced["Advanced Settings"]
        About["About"]
    end
    
    subgraph "Settings Storage"
        LocalStore["LocalStore"]
        AppSetting["appSetting Object"]
        Config["config Object"]
    end
    
    subgraph "IPC Events"
        GetSetting["app_setting handle"]
        UpdateSetting["update_setting_value"]
        CheckUpdate["check_for_update"]
        RestartApp["restart_app"]
    end
    
    Template --> Component
    Component --> Service
    
    Component --> ScreenCapture
    Component --> Timer
    Component --> Update
    Component --> Advanced
    Component --> About
    
    Component --> LocalStore
    LocalStore --> AppSetting
    LocalStore --> Config
    
    Component --> GetSetting
    Component --> UpdateSetting
    Component --> CheckUpdate
    Component --> RestartApp
```

**Sources:**
- [packages/desktop-ui-lib/src/lib/settings/settings.component.ts:95]()
- [packages/desktop-ui-lib/src/lib/settings/settings.component.html:1-951]()

### Configuration Objects

**appSetting object:**
```typescript
appSetting = {
  timerStarted: boolean;
  randomScreenshotTime: number;
  trackOnPcSleep: boolean;
  preventDisplaySleep: boolean;
  visibleAwOption: boolean;
  visibleWakatimeOption: boolean;
  preferredLanguage: LanguagesEnum;
  enforced: boolean;
  alwaysOn: boolean;
  automaticUpdate: boolean;
  automaticUpdateDelay: number;
  monitor: { captured: 'all' | 'active-only' };
  screenshotNotification: boolean;
  simpleScreenshotNotification: boolean;
  mutedNotification: boolean;
  timer: { updatePeriod: number };
  zone: ZoneEnum;
}
```

**config object:**
```typescript
config = {
  db: 'better-sqlite' | 'sqlite' | 'postgres' | 'mysql';
  postgres: { dbHost, dbPort, dbUsername, dbPassword, dbName };
  isLocalServer: boolean;
  serverType: 'integrated' | 'custom' | 'live';
  serverUrl: string;
  awPort: string;
  awHost: string;
  port: number;
  host: string;
  secureProxy: { ssl: { key, cert }, secure, enable };
  autoStart: boolean;
}
```

**Sources:**
- [packages/desktop-ui-lib/src/lib/settings/settings.component.ts:399-447]()

### Screen Capture Settings

Configures screenshot capture behavior.

**Options:**
- **Monitor capture mode**: All monitors vs. active monitor only
- **Notification type**: Detailed (with preview) vs. simple (native OS)
- **Sound notification**: Play sound on screenshot capture
- **Update period**: Frequency of screenshot capture (5-60 minutes)
- **Random screenshot time**: Add randomness to capture timing

**Sources:**
- [packages/desktop-ui-lib/src/lib/settings/settings.component.html:26-203]()

### Timer Settings

Configures time tracking behavior.

**Options:**
- **Update period**: How often to sync activities (5-60 minutes)
- **Random screenshot time**: Randomize capture within period
- **Track on PC sleep**: Continue tracking when system sleeps
- **Prevent display sleep**: Keep screen active during tracking
- **Timezone**: Local vs. UTC time tracking
- **Always-on widget**: Show mini widget overlay

**Sources:**
- [packages/desktop-ui-lib/src/lib/settings/settings.component.html:204-351]()

### Update Settings

Configures automatic update behavior.

**Options:**
- **Automatic update**: Enable/disable auto-updates
- **Update interval**: Check frequency (30 min to 24 hours)
- **Prerelease versions**: Include beta releases
- **Update server**: GitHub, DigitalOcean, or custom

**Sources:**
- [packages/desktop-ui-lib/src/lib/settings/settings.component.html:352-487]()

### Advanced Settings

Provides server, database, and integration configuration.

**Options:**
- **Server type**: Integrated, custom, or live
- **Server URL**: API endpoint
- **Database**: SQLite, PostgreSQL, MySQL (variant-specific)
- **Proxy configuration**: SSL certificates, secure mode
- **Third-party integrations**: OAuth providers, API keys
- **Startup behavior**: Auto-launch, minimize on startup

**Sources:**
- [packages/desktop-ui-lib/src/lib/settings/settings.component.html:488-951]()

---

## Offline Synchronization System

The desktop applications include a sophisticated offline synchronization system using queue-based processing.

**Diagram: Offline Sync Architecture**

```mermaid
graph TB
    subgraph "Queue System"
        SequenceQueue["SequenceQueue<br/>Base Queue Class"]
        InterruptedQueue["InterruptedSequenceQueue<br/>Failed Sequences"]
        TimeSlotQueue["TimeSlotQueueService<br/>Time Slot Queue"]
    end
    
    subgraph "Queue Processing"
        Enqueue["enqueue()<br/>Add to queue"]
        Process["process()<br/>Process sequences"]
        Retry["retry()<br/>Retry failed"]
    end
    
    subgraph "Sync States"
        Pending["PENDING"]
        InProgress["IN_PROGRESS"]
        Syncing["SYNCING"]
        Synced["SYNCED"]
        Failed["FAILED"]
    end
    
    subgraph "State Updates"
        UpdateSyncState["UPDATE_SYNC_STATE<br/>IPC Event"]
        ViewUpdater["ViewQueueStateUpdater<br/>UI State"]
    end
    
    TimeSlotQueue --> SequenceQueue
    InterruptedQueue --> SequenceQueue
    
    SequenceQueue --> Enqueue
    SequenceQueue --> Process
    SequenceQueue --> Retry
    
    Process --> Pending
    Pending --> InProgress
    InProgress --> Syncing
    Syncing --> Synced
    Syncing --> Failed
    Failed --> InterruptedQueue
    
    Process --> UpdateSyncState
    UpdateSyncState --> ViewUpdater
```

**Sources:**
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts:76-82]()
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts:729-747]()

### Queue-Based Processing

The offline sync system uses a sequence-based queue to ensure ordered processing of time tracking events.

**Key concepts:**
- **Sequence**: A unit of work (e.g., time slot creation, screenshot upload)
- **Queue**: Ordered list of sequences awaiting processing
- **Interrupted Queue**: Failed sequences awaiting retry

**Queue lifecycle:**
```typescript
interface ISequence {
  id: string;
  type: string;
  data: any;
  createdAt: Date;
  state: TimerSyncStateEnum;
}

enum TimerSyncStateEnum {
  PENDING = 'PENDING',
  IN_PROGRESS = 'IN_PROGRESS',
  SYNCING = 'SYNCING',
  SYNCED = 'SYNCED',
  FAILED = 'FAILED'
}
```

**Sources:**
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts:78-79]()

### Time Slot Queue Service

The `TimeSlotQueueService` manages the queue of time slot updates.

**Key observables:**
- `viewQueueStateUpdater$`: Emits queue size and progress state
- `updater$`: Emits when new time slots are available

**UI integration:**
```typescript
this._timeSlotQueueService.viewQueueStateUpdater$
  .pipe(
    tap(({ inProgress }) => 
      this._inQueue$.next({
        ...this.inQueue,
        inProgress
      })
    )
  )
  .subscribe();
```

**Sources:**
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts:737-747]()

### Sync State Visualization

The UI displays sync state in the footer with queue size and progress indicator.

**Footer states:**
- **Synced** (✓): All sequences processed
- **Queued** (number badge): Sequences waiting
- **Syncing** (spinner): Currently processing

**Sources:**
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.html:233-258]()

---

## Auto-Update System

Desktop applications include automatic update checking and installation via `electron-updater`.

**Diagram: Auto-Update Flow**

```mermaid
sequenceDiagram
    participant App as Application
    participant Updater as DesktopUpdater
    participant Server as Update Server
    participant UI as Settings UI
    participant User
    
    App->>Updater: Initialize on ready
    Updater->>Updater: setupUpdater()
    
    alt Automatic Update Enabled
        loop Every interval
            Updater->>Server: checkForUpdates()
            Server-->>Updater: Update info
            
            alt Update Available
                Updater->>UI: 'update_available' event
                UI-->>User: Show notification
                Updater->>Server: downloadUpdate()
                
                loop Download Progress
                    Server-->>Updater: Progress events
                    Updater->>UI: 'download_on_progress'
                    UI-->>User: Show progress bar
                end
                
                Server-->>Updater: Download complete
                Updater->>UI: 'update_downloaded' event
                UI-->>User: Show "Restart to Update"
            end
        end
    else Manual Check
        User->>UI: Click "Check for Updates"
        UI->>Updater: checkUpdate()
        Updater->>Server: checkForUpdates()
    end
    
    User->>UI: Click "Restart and Install"
    UI->>App: 'restart_and_update' event
    App->>Updater: quitAndInstall()
```

**Sources:**
- [apps/desktop-timer/src/index.ts:388-396]()
- [packages/desktop-ui-lib/src/lib/settings/settings.component.ts:655-739]()

### DesktopUpdater Class

The `DesktopUpdater` class wraps `electron-updater` with custom configuration.

**Configuration:**
```typescript
const updater = new DesktopUpdater({
  repository: process.env.REPO_NAME,
  owner: process.env.REPO_OWNER,
  typeRelease: 'releases'
});
```

**Key methods:**
- `checkUpdate()`: Manually check for updates
- `cancel()`: Cancel in-progress download
- `quitAndInstall()`: Install update and restart

**Sources:**
- [apps/desktop-timer/src/index.ts:83-87]()

### Update Events

The updater emits events to the settings UI via IPC.

| Event | Trigger | UI Action |
|-------|---------|-----------|
| `update_not_available` | No update found | Show "Up to date" message |
| `update_available` | Update found | Show "Update available" button |
| `download_on_progress` | Download progress | Update progress bar |
| `update_downloaded` | Download complete | Enable "Restart to Update" |
| `error_update` | Update failed | Show error message |

**Sources:**
- [packages/desktop-ui-lib/src/lib/settings/settings.component.ts:663-739]()

### Update Server Configuration

Updates can be fetched from multiple sources:

**Options:**
- **GitHub Releases**: Default, uses GitHub API
- **DigitalOcean Spaces**: CDN-hosted releases
- **Local Server**: Custom update server

**Sources:**
- [packages/desktop-ui-lib/src/lib/settings/settings.component.ts:528-532]()

---

## Desktop Server Modes

The Desktop Full and Desktop Server applications support embedded API server mode.

**Diagram: Server Startup Flow**

```mermaid
sequenceDiagram
    participant Setup as Setup Window
    participant Main as Main Process
    participant Fork as fork()
    participant API as API Server Process
    participant DB as Database
    participant UI as Time Tracker UI
    
    Setup->>Main: Submit configuration
    Main->>Main: updateApplicationConfig()
    Main->>Main: setGlobalVariable()
    Main->>Main: Set environment variables
    
    alt Integrated Server Mode
        Main->>Fork: Fork API server
        Fork->>API: Start Node process
        API->>DB: Connect to database
        API->>DB: Run migrations
        API-->>Main: Server ready event
    end
    
    Main->>UI: Show time tracker window
    UI->>UI: Ping server
    
    loop Until server responds
        UI->>API: GET /api
        API-->>UI: 200 OK
    end
    
    UI->>Main: server_is_ready event
    Main->>Main: Start desktop API
    Main->>UI: ready_to_show_renderer
```

**Sources:**
- [apps/desktop/src/index.ts:297-431]()
- [apps/desktop-timer/src/app/app.component.ts:54-88]()

### Embedded API Server

Desktop Full can run a complete Gauzy API server using Node.js `fork()`.

**Server startup:**
```typescript
async function startServer(setupConfig: DesktopSetupConfig) {
  // Set environment variables
  process.env.API_PORT = setupConfig.port;
  process.env.API_HOST = '0.0.0.0';
  process.env.API_BASE_URL = `http://127.0.0.1:${setupConfig.port}`;
  
  // Configure database
  if (setupConfig.db === 'sqlite') {
    process.env.DB_PATH = sqlite3filename;
    process.env.DB_TYPE = 'sqlite';
  } else if (setupConfig.db === 'postgres') {
    process.env.DB_TYPE = 'postgres';
    process.env.DB_HOST = setupConfig.postgres.dbHost;
    process.env.DB_PORT = setupConfig.postgres.dbPort;
    // ...
  }
  
  // Start server process
  await server.start(
    { api: path.join(__dirname, 'api/main.js') },
    process.env,
    appWindowManager.setupWindow,
    signal
  );
}
```

**Sources:**
- [apps/desktop/src/index.ts:297-369]()

### Server Ping and Ready

The UI pings the API server until it's ready to accept requests.

**Ping mechanism:**
```typescript
this.electronService
  .fromEvent<{ host: string }>('server_ping')
  .pipe(
    switchMap((arg) =>
      interval(1000).pipe(
        exhaustMap(() =>
          from(this.appService.pingServer(arg)).pipe(
            map(() => 200),
            catchError((err) => of(err?.status ?? 0))
          )
        ),
        takeWhile((status) => status !== 200, true),
        filter((status) => status === 200),
        tap(() => {
          this.electronService.ipcRenderer.send('server_is_ready');
        })
      )
    )
  )
  .subscribe();
```

**Sources:**
- [apps/desktop-timer/src/app/app.component.ts:63-88]()

### Desktop API Process

After the main API server is ready, a separate "Desktop API" process is forked to handle desktop-specific operations.

**Desktop API responsibilities:**
- Timer event processing
- Screenshot coordination
- Notification management
- Offline queue processing

**Startup:**
```typescript
ipcMain.on('server_is_ready', async () => {
  onWaitingServer = false;
  if (!isAlreadyRun) {
    // Fork desktop API process
    serverDesktop = fork(path.join(__dirname, './desktop-api/main.js'));
    
    // Setup timer IPC handlers
    ipcTimer(
      store,
      knex,
      setupWindow,
      timeTrackerWindow,
      notificationWindow,
      settingsWindow,
      imageView,
      { ...environment },
      createSettingsWindow,
      pathWindow,
      soundFile,
      alwaysOn
    );
    
    isAlreadyRun = true;
  }
});
```

**Sources:**
- [apps/desktop-timer/src/index.ts:457-484]()
- [apps/desktop/src/index.ts:646-685]()

---

## Platform-Specific Features

Desktop applications leverage Electron's native APIs for platform-specific functionality.

### Tray Icon

All desktop apps create a system tray icon with a context menu.

**Tray menu:**
- Show/Hide window
- Start/Stop timer (Desktop Timer/Full)
- Settings
- Exit

**Implementation:**
```typescript
tray = TrayIconFactory.create(
  environment,
  pathWindow,
  path.join(__dirname, 'assets', 'icons', 'tray', 'icon.png')
);
```

**Sources:**
- [apps/desktop-timer/src/index.ts:311]()
- [apps/desktop/src/index.ts:433-447]()

### Launch on Startup

Desktop apps can be configured to launch automatically on system startup.

**Platform implementations:**
- **macOS**: `app.setLoginItemSettings()` with `openAtLogin`
- **Windows**: Registry entry with command-line args
- **Linux**: Desktop entry file

**Sources:**
- [apps/desktop-timer/src/index.ts:680-707]()
- [apps/desktop/src/index.ts:864-891]()

### Screenshot Capture

Screenshots are captured using Electron's `desktopCapturer` API.

**Capture process:**
```typescript
const sources = await this.electronService.desktopCapturer.getSources({
  types: ['screen'],
  thumbnailSize: thumbSize
});

sources.forEach((source) => {
  screens.push({
    img: source.thumbnail.toPNG(),
    name: source.name,
    id: source.display_id
  });
});
```

**Sources:**
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts:1011-1023]()

### Notification System

Desktop apps support both custom and native OS notifications.

**Notification types:**
- **Detailed notification**: Custom window with screenshot preview
- **Simple notification**: Native OS notification
- **Sound notification**: Play audio on screenshot capture

**Sources:**
- [packages/desktop-ui-lib/src/lib/settings/settings.component.html:100-202]()

### Prevent Display Sleep

Desktop apps can prevent the display from sleeping during time tracking.

**Implementation:** Uses Electron's PowerSaveBlocker API to prevent system sleep.

**Sources:**
- [packages/desktop-ui-lib/src/lib/settings/settings.component.html:273-287]()

---

## Multi-Platform Build System

Desktop applications are built for five platforms using GitHub Actions.

**Build matrix:**
| Platform | Architectures | Output Formats |
|----------|--------------|----------------|
| **Windows** | x64, ARM64 | `.exe`, `.appx` |
| **macOS** | x64, ARM64 (M1) | `.dmg`, `.zip` |
| **Linux** | x64, ARM64 | `.AppImage`, `.snap`, `.deb` |

### Build Pipeline

Each desktop app has dedicated GitHub Actions workflows for building releases.

**Workflow files:**
- `.github/workflows/desktop-timer-app-stage.yml` - Desktop Timer builds
- `.github/workflows/desktop-app-stage.yml` - Desktop Full builds  
- `.github/workflows/server-app-stage.yml` - Desktop Server builds

**Build steps:**
1. Checkout repository
2. Setup Node.js and Yarn
3. Install dependencies
4. Build application with NX
5. Package with electron-builder
6. Sign and notarize (macOS/Windows)
7. Upload artifacts

**Sources:**
Based on the workflow file reference from the high-level diagrams

### Code Signing

**macOS:**
- Developer ID certificate required
- Notarization with Apple
- Entitlements for sandboxing

**Windows:**
- Authenticode certificate
- Timestamp server for validation

**Linux:**
- No signing required
- Snap packages use Snapcraft signing

### Distribution Channels

**Direct download:**
- GitHub Releases page
- Attached build artifacts

**App stores:**
- Snap Store (Linux)
- Microsoft Store (Windows, future)
- Mac App Store (macOS, future)

---

## Summary

The Ever Gauzy desktop applications provide a sophisticated Electron-based platform for time tracking and business management. Key architectural features include:

- **Three application variants** optimized for different use cases
- **Shared UI components** in `packages/desktop-ui-lib` for code reuse
- **Robust IPC communication** between main and renderer processes
- **Offline-first architecture** with queue-based synchronization
- **Automatic updates** with configurable check intervals
- **Embedded server mode** for standalone operation
- **Multi-platform support** with native OS integration
- **Screenshot capture** and activity monitoring
- **Comprehensive settings** for customization

The architecture separates concerns cleanly between Electron's main process (native OS operations, window management, database) and renderer process (Angular UI), enabling a responsive user experience while maintaining offline capabilities and data integrity.

**Sources:**
- [apps/desktop-timer/src/index.ts:1-821]()
- [apps/desktop/src/index.ts:1-925]()
- [packages/desktop-ui-lib/src/lib/time-tracker/time-tracker.component.ts:1-2830]()
- [packages/desktop-ui-lib/src/lib/settings/settings.component.ts:1-1275]()

---

