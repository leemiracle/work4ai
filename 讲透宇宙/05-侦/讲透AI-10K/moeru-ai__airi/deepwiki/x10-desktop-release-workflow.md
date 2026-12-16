<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Desktop Release Workflow · fetched 2026-11-19 -->

# Desktop Release Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/plan-tamagotchi-updates.test.ts](.github/scripts/plan-tamagotchi-updates.test.ts)
- [.github/scripts/plan-tamagotchi-updates.ts](.github/scripts/plan-tamagotchi-updates.ts)
- [.github/workflows/release-tamagotchi.yml](.github/workflows/release-tamagotchi.yml)
- [apps/stage-pocket/src/main.ts](apps/stage-pocket/src/main.ts)
- [apps/stage-tamagotchi-kirie/src-web/src/renderer/main.ts](apps/stage-tamagotchi-kirie/src-web/src/renderer/main.ts)
- [apps/stage-tamagotchi/electron-builder.config.ts](apps/stage-tamagotchi/electron-builder.config.ts)
- [apps/stage-tamagotchi/ergo.config.ts](apps/stage-tamagotchi/ergo.config.ts)
- [apps/stage-tamagotchi/scripts/artifacts-metadata.ts](apps/stage-tamagotchi/scripts/artifacts-metadata.ts)
- [apps/stage-tamagotchi/scripts/collect-installer-files.test.ts](apps/stage-tamagotchi/scripts/collect-installer-files.test.ts)
- [apps/stage-tamagotchi/scripts/collect-installer-files.ts](apps/stage-tamagotchi/scripts/collect-installer-files.ts)
- [apps/stage-tamagotchi/scripts/merge-latest-mac.ts](apps/stage-tamagotchi/scripts/merge-latest-mac.ts)
- [apps/stage-tamagotchi/scripts/rename-artifacts.ts](apps/stage-tamagotchi/scripts/rename-artifacts.ts)
- [apps/stage-tamagotchi/scripts/utils.ts](apps/stage-tamagotchi/scripts/utils.ts)
- [apps/stage-tamagotchi/src/main/configs/global.test.ts](apps/stage-tamagotchi/src/main/configs/global.test.ts)
- [apps/stage-tamagotchi/src/main/configs/global.ts](apps/stage-tamagotchi/src/main/configs/global.ts)
- [apps/stage-tamagotchi/src/main/services/electron/auto-updater.test.ts](apps/stage-tamagotchi/src/main/services/electron/auto-updater.test.ts)
- [apps/stage-tamagotchi/src/main/services/electron/auto-updater.ts](apps/stage-tamagotchi/src/main/services/electron/auto-updater.ts)
- [apps/stage-tamagotchi/src/renderer/main.ts](apps/stage-tamagotchi/src/renderer/main.ts)
- [apps/stage-tamagotchi/src/renderer/pages/about.vue](apps/stage-tamagotchi/src/renderer/pages/about.vue)
- [apps/stage-tamagotchi/src/shared/eventa/index.ts](apps/stage-tamagotchi/src/shared/eventa/index.ts)
- [apps/stage-tamagotchi/src/shared/update-channels.test.ts](apps/stage-tamagotchi/src/shared/update-channels.test.ts)
- [apps/stage-tamagotchi/src/shared/update-channels.ts](apps/stage-tamagotchi/src/shared/update-channels.ts)
- [apps/stage-tamagotchi/uno.config.ts](apps/stage-tamagotchi/uno.config.ts)
- [apps/stage-web/src/main.ts](apps/stage-web/src/main.ts)
- [apps/stage-web/uno.config.ts](apps/stage-web/uno.config.ts)
- [packages/i18n/src/locales/en/tamagotchi/stage.yaml](packages/i18n/src/locales/en/tamagotchi/stage.yaml)
- [packages/i18n/src/locales/zh-Hans/tamagotchi/stage.yaml](packages/i18n/src/locales/zh-Hans/tamagotchi/stage.yaml)
- [packages/stage-ui/src/components/misc/container-error.story.vue](packages/stage-ui/src/components/misc/container-error.story.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/tool-call-group.story.vue](packages/stage-ui/src/components/scenarios/chat/components/tool-call-group.story.vue)
- [packages/stage-ui/stories/setup.ts](packages/stage-ui/stories/setup.ts)
- [packages/stage-ui/uno.config.ts](packages/stage-ui/uno.config.ts)
- [packages/ui/src/components/misc/container-error.vue](packages/ui/src/components/misc/container-error.vue)
- [uno.config.ts](uno.config.ts)

</details>



This page documents the full technical details of the `Stage Tamagotchi` desktop application release workflow, which is based on Electron. It describes the multi-platform build matrix, code signing strategies, artifact renaming mechanics, auto-update manifest generation, and runtime integration with the auto-updater. The workflow is automated via GitHub Actions and related build scripts.

---

## 1. Desktop Workflow Overview

The desktop release workflow is configured in the GitHub Actions workflow file `[.github/workflows/release-tamagotchi.yml]()`. It supports three distinct triggers: GitHub Release events of type `published` or `released`, scheduled nightly builds via cron, and manual dispatch inputs through the workflow UI `[.github/workflows/release-tamagotchi.yml:24-66]()`.

The workflow executes parallel jobs across a matrix of platform and architecture targets for macOS (Intel and ARM64), Linux (x64 and ARM64), and Windows (x64) `[.github/workflows/release-tamagotchi.yml:132-166]()`.

### Workflow Structure and Flow

Title: "Workflow Execution and Build Orchestration"
```mermaid
graph TB
    subgraph "Triggers"
        releaseEvent["GitHubReleaseEvent"]
        scheduleEvent["DailyScheduleEvent"]
        dispatchEvent["WorkflowDispatchEvent"]
    end

    subgraph "UpdatePlanning"
        updatesJob["updates (Plan Updates)"]
    end

    subgraph "PlatformMatrixJobs"
        buildJob["build (Build)"]
        macX64["macos-15-intel"]
        macARM["macos-26"]
        linuxX64["ubuntu-latest"]
        linuxARM["ubuntu-24.04-arm"]
        winX64["windows-latest"]
    end

    subgraph "BuildSteps"
        checkout["ActionsCheckout"]
        pnpmSetup["PnpmSetup"]
        buildPackages["PnpmRunBuildPackages"]
        godotExport["GodotExportHeadless"]
        electronBuild["ElectronBuilderBuild"]
    end

    subgraph "ArtifactManagement"
        renameScript["rename-artifacts.ts"]
        utilsTs["utils.ts"]
        uploadArtifacts["UploadArtifacts"]
        publishRelease["GitHubReleasePublish"]
    end

    releaseEvent --> updatesJob
    scheduleEvent --> updatesJob
    dispatchEvent --> updatesJob

    updatesJob --> buildJob
    buildJob -- "strategy: matrix" --> macX64
    buildJob -- "strategy: matrix" --> macARM
    buildJob -- "strategy: matrix" --> linuxX64
    buildJob -- "strategy: matrix" --> linuxARM
    buildJob -- "strategy: matrix" --> winX64

    macX64 --> checkout
    macARM --> checkout
    linuxX64 --> checkout
    linuxARM --> checkout
    winX64 --> checkout

    checkout --> pnpmSetup
    pnpmSetup --> buildPackages
    buildPackages --> godotExport
    godotExport --> electronBuild

    electronBuild --> renameScript
    renameScript -.-> utilsTs

    renameScript --> uploadArtifacts
    uploadArtifacts --> publishRelease
```

Sources:
`[.github/workflows/release-tamagotchi.yml:1-66]()`
`[.github/workflows/release-tamagotchi.yml:73-114]()`
`[.github/workflows/release-tamagotchi.yml:116-171]()`

---

## 2. Desktop Trigger Modes

The workflow supports three main triggering modes that control version selection and publishing behavior.

### Release Mode
- Triggered automatically by GitHub Release events of type `published` or `released` `[.github/workflows/release-tamagotchi.yml:34-39]()`.
- Uses the exact git tag version as release version via `[apps/stage-tamagotchi/scripts/utils.ts:19-25]()`.
- Uploads packaged artifacts and publishes them on GitHub Releases using `electron-builder`’s publish configuration.

### Nightly Mode
- Triggered by scheduled daily cron jobs `[.github/workflows/release-tamagotchi.yml:64-65]()`.
- Generates a nightly version string like `nightly-YYYYMMDD-{git-sha}` by running `git log -1 --pretty=format:"%H"` and formatting the output via `[apps/stage-tamagotchi/scripts/utils.ts:9-17]()`.
- Analytics flags and update channels are conditionally enabled based on this running mode `[.github/workflows/release-tamagotchi.yml:124-127]()`.

### Manual Mode
- Can be manually triggered via the `workflow_dispatch` event `[.github/workflows/release-tamagotchi.yml:40-63]()`.
- Supports inputs for:
  - `build_only` — build without publishing `[.github/workflows/release-tamagotchi.yml:41-46]()`.
  - `artifacts_only` — build and upload artifacts only `[.github/workflows/release-tamagotchi.yml:47-51]()`.
  - `tag` — specify a custom git tag or version `[.github/workflows/release-tamagotchi.yml:52-55]()`.
  - `platform` — build only selected platforms (`windows`, `macos`, `linux`, or `all`) `[.github/workflows/release-tamagotchi.yml:56-63]()`.

Sources:
`[.github/workflows/release-tamagotchi.yml:16-66]()`
`[apps/stage-tamagotchi/scripts/utils.ts:9-17]()`

---

## 3. Platform-Specific Desktop Builds & Code Signing

### Build Matrix

The release workflow defines a build matrix for concurrent platform builds with specific environment parameters and builder arguments `[.github/workflows/release-tamagotchi.yml:128-166]()`.

| OS               | Artifact Name    | Target                         | Builder Args      | Architecture | Skip Condition                                                              |
|------------------|------------------|--------------------------------|-------------------|--------------|-----------------------------------------------------------------------------|
| macos-15-intel   | darwin-x64       | x86_64-apple-darwin            | --macos --x64     | x64          | `inputs.platform != '' && inputs.platform != 'all' && inputs.platform != 'macos'` |
| macos-26         | darwin-arm64     | aarch64-apple-darwin           | --macos --arm64   | arm64        | `inputs.platform != '' && inputs.platform != 'all' && inputs.platform != 'macos'` |
| ubuntu-latest    | linux-x64        | x86_64-unknown-linux-gnu       | --linux --x64     | x64          | `inputs.platform != '' && inputs.platform != 'all' && inputs.platform != 'linux'` |
| ubuntu-24.04-arm | linux-arm64      | aarch64-unknown-linux-gnu      | --linux --arm64   | arm64        | `inputs.platform != '' && inputs.platform != 'all' && inputs.platform != 'linux'` |
| windows-latest   | windows-x64-setup| x86_64-pc-windows-msvc         | --windows --x64   | x64          | `inputs.platform != '' && inputs.platform != 'all' && inputs.platform != 'windows'` |

### macOS Code Signing & Icon Format

- The `electron-builder` configuration in `[apps/stage-tamagotchi/electron-builder.config.ts:10-42]()` checks the installed Xcode version using `hasXcode26OrAbove()` to decide whether to use the `.icon` format (Xcode 26+) or the older `.icns` format for app icons.
- If Xcode < 26 is detected, `.icns` is used with a warning logged. Xcode 26+ enables `.icon` format.

### Bundling Godot Sidecar

- The Godot engine stage is built separately per platform and placed inside the Electron app bundle under the `godot-stage` folder via `extraResources` in `[apps/stage-tamagotchi/electron-builder.config.ts:116-122]()`.
- This allows the desktop app to execute the Godot sidecar runtime for character rendering.

Sources:
`[.github/workflows/release-tamagotchi.yml:128-166]()`
`[apps/stage-tamagotchi/electron-builder.config.ts:10-42]()`
`[apps/stage-tamagotchi/electron-builder.config.ts:116-122]()`

---

## 4. Artifact Management, Renaming & Manifests

### Artifact Renaming Script and Utility Functions

After Electron builds produce platform executables and installer files, pipeline utility functions handle:

- Resolving the release version via `getVersion()` in `[apps/stage-tamagotchi/scripts/utils.ts:9-52]()`, which supports nightly tags, manual overrides, and fallbacks.
- Mapping filenames for each platform using `getFilenames()` and `mapArchFor()` logic which converts builder targets to architecture labels `[apps/stage-tamagotchi/scripts/utils.ts:92-121, 190-208]()`. For example, `x86_64-pc-windows-msvc` maps to `x64`.
- Applying template strings via `applyTemplateOfArtifactName()` for consistent artifact naming across builds `[apps/stage-tamagotchi/scripts/utils.ts:59-75]()`.

### Auto-Update Manifests and Architecture-Awareness

- Update metadata files use architecture-aware channels, e.g., `latest-x64.yml` and `latest-arm64-mac.yml`.
- `electron-builder` configures publish channels dynamically using the `${arch}` placeholder in `channel: 'latest-${arch}'`, which expands correctly during compilation `[apps/stage-tamagotchi/electron-builder.config.ts:133-144]()`.

### Artifact Processing Overview

Title: "Artifact Processing Pipeline"
```mermaid
graph TD
    subgraph "BuildEntity"
        buildStep["electron-builder build produces artifacts"]
    end
    subgraph "UtilityEntity"
        utilsTs["utils.ts getVersion getFilenames mapArchFor applyTemplateOfArtifactName"]
    end
    subgraph "RenamingEntity"
        renameScript["rename-artifacts.ts renames and prepares artifacts"]
        mergeMac["merge-latest-mac.ts merges macOS manifests"]
    end

    buildStep --> renameScript
    renameScript --> utilsTs
    buildStep --> mergeMac
    mergeMac --> utilsTs
```

Sources:
`[apps/stage-tamagotchi/scripts/utils.ts:9-52]()`
`[apps/stage-tamagotchi/scripts/utils.ts:92-121]()`
`[apps/stage-tamagotchi/scripts/utils.ts:190-208]()`
`[apps/stage-tamagotchi/electron-builder.config.ts:133-144]()`

---

## 5. Auto-Updater Integration & Runtime Preferences

The application integrates with `electron-updater` to manage runtime update checks and installation, exposing update states to the Electron renderer via IPC eventa handlers.

### Auto-Updater Main Process Service Layer

Located at `[apps/stage-tamagotchi/src/main/services/electron/auto-updater.ts:1-169]()`, this module:

- Wraps and configures `electron-updater` with dynamic release channel selection based on environment variables and stored user preferences `[apps/stage-tamagotchi/src/main/services/electron/auto-updater.ts:52-60]()`.
- Maps the status of the updater to AIRI states via `stateFromStatus()` `[apps/stage-tamagotchi/src/main/services/electron/auto-updater.ts:112-150]()`.
- Evaluates whether Windows installations require administrator privileges for updates based on target install paths `[apps/stage-tamagotchi/src/main/services/electron/auto-updater.ts:62-87]()`.

### Renderer Process UI Integration

In `[apps/stage-tamagotchi/src/renderer/pages/about.vue:1-163]()`:

- The updater composable `useElectronAutoUpdater()` provides reactive state exposing status, errors, progress, and action handlers (`checkForUpdates()`, `downloadUpdate()`, `quitAndInstall()`) `[apps/stage-tamagotchi/src/renderer/pages/about.vue:28-34]()`.
- The UI offers channel selection for update lanes, binding to preferences stored in Electron's main process via eventa IPC handlers `electronGetUpdaterPreferences` and `electronSetUpdaterPreferences` `[apps/stage-tamagotchi/src/renderer/pages/about.vue:20-21, 70-77]()`.
- Handles downgrade detection via semver comparison `[apps/stage-tamagotchi/src/renderer/pages/about.vue:119-128]()`.

Sources:
`[apps/stage-tamagotchi/src/main/services/electron/auto-updater.ts:52-87]()`
`[apps/stage-tamagotchi/src/main/services/electron/auto-updater.ts:112-150]()`
`[apps/stage-tamagotchi/src/renderer/pages/about.vue:28-34]()`
`[apps/stage-tamagotchi/src/renderer/pages/about.vue:119-128]()`

---

## Summary Bridge Diagram: Natural Language to Code Entities

Title: "Bridge Natural Language to Code Implementation"
```mermaid
graph LR
  githubReleaseEvent["GitHubReleaseEvent"] -->|Triggers| releaseTamagotchiYml["release-tamagotchi.yml"]
  scheduledCron["ScheduledCron"] -->|Triggers| releaseTamagotchiYml
  workflowDispatch["WorkflowDispatch"] -->|Triggers| releaseTamagotchiYml

  releaseTamagotchiYml --> updatesJob["updates (Plan Updates)"]
  updatesJob --> buildJob["build (Build)"]

  buildJob --> matrixJobs["MatrixJobs (macOS, Linux, Windows)"]

  matrixJobs --> stepsPerJob["StepsPerJob"]
  stepsPerJob --> checkout["actions/checkout@v6"]
  stepsPerJob --> pnpmSetup["pnpm/setup@v2"]
  stepsPerJob --> buildPackages["pnpm run build:packages"]
  stepsPerJob --> exportGodot["GodotExportHeadless"]
  stepsPerJob --> electronBuild["electron-builder"]

  electronBuild --> renameArtifacts["rename-artifacts.ts"]
  renameArtifacts --> utils["utils.ts getVersion mapArchFor"]

  renameArtifacts --> uploadToGitHubRelease["UploadToGitHubRelease"]

  electronBuild --> mergeManifests["merge-latest-mac.ts"]

  mergeManifests --> utils

  subgraph AutoUpdaterIntegration
    autoUpdaterService["auto-updater.ts"]
    autoUpdaterService --> channelParsing["getChosenUpdateLane"]
    autoUpdaterService --> adminDetection["requiresAdminForInstallPath"]
    autoUpdaterService --> stateFromStatus["stateFromStatus"]

    aboutPage["about.vue"] -->|IPC| autoUpdaterService
    aboutPage --> useElectronAutoUpdater["useElectronAutoUpdater"]
    aboutPage --> channelSelectionUI["selectedUpdateChannel"]
    aboutPage --> updateStatusUI["downloadedStatusText"]
    aboutPage --> isDowngradeUpdate["isDowngradeUpdate"]
  end
```

Sources:
`[.github/workflows/release-tamagotchi.yml:1-171]()`
`[apps/stage-tamagotchi/scripts/utils.ts:9-208]()`
`[apps/stage-tamagotchi/src/main/services/electron/auto-updater.ts:52-87]()`
`[apps/stage-tamagotchi/src/main/services/electron/auto-updater.ts:112-150]()`
`[apps/stage-tamagotchi/src/renderer/pages/about.vue:28-34]()`
`[apps/stage-tamagotchi/src/renderer/pages/about.vue:119-128]()`

---

## References

| Area                         | File/Lines                                  |
|------------------------------|---------------------------------------------|
| GitHub Actions Workflow       | `[.github/workflows/release-tamagotchi.yml:1-66,128-166]()` |
| Versioning & Filename Utils   | `[apps/stage-tamagotchi/scripts/utils.ts:9-208]()` |
| Electron Builder Config       | `[apps/stage-tamagotchi/electron-builder.config.ts:10-42,133-144]()` |
| Auto-Updater Service Layer    | `[apps/stage-tamagotchi/src/main/services/electron/auto-updater.ts:52-87,112-150]()` |
| Renderer Updater UI           | `[apps/stage-tamagotchi/src/renderer/pages/about.vue:18-34,119-128]()` |

---

