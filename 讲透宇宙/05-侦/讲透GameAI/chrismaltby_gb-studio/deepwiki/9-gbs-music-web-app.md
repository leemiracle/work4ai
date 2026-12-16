<!-- source: DeepWiki mcp.deepwiki.com · repo chrismaltby/gb-studio · page 9 GBS Music Web App · fetched 2026-11-12 -->

# GBS Music Web App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/apps/gbs-music-web/components/MusicWebApp.tsx
- src/apps/gbs-music-web/components/MusicWebCredits.tsx
- src/apps/gbs-music-web/components/MusicWebSplash.tsx
- src/apps/gbs-music-web/components/MusicWebToolbar.tsx
- src/apps/gbs-music-web/components/MusicWebViewSelect.tsx
- src/apps/gbs-music-web/components/assets/piano.png
- src/apps/gbs-music-web/components/assets/piano_dark.png
- src/apps/gbs-music-web/components/assets/tracker.png
- src/apps/gbs-music-web/components/assets/tracker_dark.png
- src/apps/gbs-music-web/components/hooks/useMusicWorkspace.ts
- src/apps/gbs-music-web/components/ui/icons/app_music_icon_180.png
- src/apps/gbs-music-web/data/musicExamples.ts
- src/apps/gbs-music-web/index.html
- src/apps/gbs-music-web/lib/adapters.ts
- src/apps/gbs-music-web/lib/api.ts
- src/apps/gbs-music-web/lib/songBackup.ts
- src/apps/gbs-music-web/manifest.json
- src/apps/gbs-music-web/static/favicon.ico
- src/apps/gbs-music-web/static/gbs-music-web-og-image.jpg
- src/apps/gbs-music-web/static/icons/app_music_icon_180.png
- src/apps/gbs-music-web/static/icons/app_music_icon_256.png
- src/apps/gbs-music-web/store/backupMusicMiddleware.ts
- src/apps/gbs-music-web/store/configureStore.ts
- src/apps/gbs-music-web/store/projectListeners.ts
- src/apps/gbs-music-web/webpack.music.web.config.js
- src/components/music/midi/musicMidiController.ts
- src/components/ui/hooks/use-local-storage-state.ts
- src/store/features/project/projectListeners.ts
- test/apps/gbs-music-web/adapters.test.ts
- test/apps/gbs-music-web/projectListeners.test.ts
- test/uge/ugwHelper.test.ts

</details>



## Purpose and Scope

The `src/apps/gbs-music-web` directory houses the standalone, browser-based chiptune music editor app for GB Studio. It adapts the core hUGETracker functionality into a progressive web application (PWA) capable of running entirely within modern web browsers without requiring the full Electron-based desktop editor environment. 

This page serves as a high-level parent overview of the architecture, workspace management, UI components, and build configurations powering the music web app. For detailed implementation specifics, refer to the child pages:
- [Music Web Shell & Workspace](#9.1)
- [Music Web UI & Localization](#9.2)

```mermaid
graph TD
    Root["MusicWebRoot.tsx"] --> App["MusicWebApp.tsx"]
    App --> Splash["MusicWebSplash.tsx"]
    App --> Toolbar["MusicWebToolbar.tsx"]
    App --> Standalone["StandaloneMusicPage.tsx"]
    
    Toolbar --> WorkspaceHook["useMusicWorkspace.ts"]
    WorkspaceHook --> Adapters["adapters.ts"]
    WorkspaceHook --> Backup["songBackup.ts"]
    
    App --> Store["configureStore.ts"]
    Store --> Reducer["rootReducer.ts"]

    classDef default stroke:#000,fill:#fff,color:#000;
```
*Figure 1: High-level component hierarchy and code entity relationships in the GBS Music Web App.*

Sources: 
- `src/apps/gbs-music-web/components/MusicWebApp.tsx:1-228`
- `src/apps/gbs-music-web/components/MusicWebSplash.tsx:1-263`
- `src/apps/gbs-music-web/components/MusicWebToolbar.tsx:1-341`
- `src/apps/gbs-music-web/components/hooks/useMusicWorkspace.ts:1-288`
- `src/apps/gbs-music-web/lib/adapters.ts:1-683`
- `src/apps/gbs-music-web/store/configureStore.ts:1-29`

---

## 9.1 Music Web Shell & Workspace

The music web shell manages the top-level application state, view routing between the splash screen and editor workspace, document persistence via the File System Access API, and automatic song backups. 

The `MusicWebApp` component (`[src/apps/gbs-music-web/components/MusicWebApp.tsx:52-205]()`) serves as the root container. It monitors unsaved modifications via `useUnsavedChangesGuard` (`[src/apps/gbs-music-web/components/MusicWebApp.tsx:77-80]()`) and coordinates workspace loading routines supplied by `useMusicWorkspace` (`[src/apps/gbs-music-web/components/hooks/useMusicWorkspace.ts:79]()`). When running in browsers lacking persistent file system permissions, it falls back to single-document mode and in-memory document maps (`[src/apps/gbs-music-web/lib/adapters.ts:48-51]()`).

For deep technical documentation on application shells, workspace hooks, filesystem adapters, API shims, and Redux store configuration, see [Music Web Shell & Workspace](#9.1).

Sources:
- `src/apps/gbs-music-web/components/MusicWebApp.tsx:52-205`
- `src/apps/gbs-music-web/components/hooks/useMusicWorkspace.ts:79-77`
- `src/apps/gbs-music-web/lib/adapters.ts:48-81`
- `src/apps/gbs-music-web/store/configureStore.ts:1-29`

---

## 9.2 Music Web UI & Localization

The user interface of the music web app supports dual editing modes—the traditional tracker grid and a piano roll view—selectable via `MusicWebViewSelect` (`[src/apps/gbs-music-web/components/MusicWebViewSelect.tsx:72-147]()`). It includes responsive channel/instrument configuration panes, touch-friendly mobile overlays, update notification banners, and localized string resolution tied to the music web L10N manifest pipeline.

```mermaid
graph TD
    Config["configureStore.ts"] --> Store[Redux Store]
    Store --> Toolbar["MusicWebToolbar.tsx"]
    Store --> ViewSelect["MusicWebViewSelect.tsx"]
    ViewSelect --> Tracker["Tracker View"]
    ViewSelect --> Roll["Piano Roll View"]
    
    Toolbar --> Dialogs["AboutDialog & KeyboardHelpDialog"]
    Store --> L10n["l10n Manifest Pipeline"]

    classDef default stroke:#000,fill:#fff,color:#000;
```
*Figure 2: UI state and view dispatch flow connecting Redux state to display components.*

For detailed information on instrument panes, dialog modals, mobile overlay handling, and the localization pipeline, see [Music Web UI & Localization](#9.2).

Sources:
- `src/apps/gbs-music-web/components/MusicWebViewSelect.tsx:72-147`
- `src/apps/gbs-music-web/components/MusicWebToolbar.tsx:1-341`
- `src/apps/gbs-music-web/store/configureStore.ts:1-29`

---

## Build and Asset Bundling Pipeline

The GBS Music Web App is compiled independently using a dedicated Webpack configuration (`[src/apps/gbs-music-web/webpack.music.web.config.js:170-209]`). It employs optimization strategies such as asset chunking for `.uge` template and example files (`[src/apps/gbs-music-web/webpack.music.web.config.js:150-168]()`) and static precompression via `PrecompressAssetsPlugin` (`[src/apps/gbs-music-web/webpack.music.web.config.js:58-104]()`) to generate gzip and Brotli compressed bundles.

```mermaid
graph TD
    Config["webpack.music.web.config.js"] --> Rules["Rule Set & Aliases"]
    Rules --> Template["template.uge Asset Generator"]
    Rules --> Examples["examples/*.uge Chunking"]
    Config --> Plugin["PrecompressAssetsPlugin"]
    Plugin --> Output["out/music-web/ Bundle"]

    classDef default stroke:#000,fill:#fff,color:#000;
```
*Figure 3: Webpack build and asset emission pipeline for `src/apps/gbs-music-web`.*

Sources:
- `src/apps/gbs-music-web/webpack.music.web.config.js:58-104`
- `src/apps/gbs-music-web/webpack.music.web.config.js:150-209`

---

